#!/usr/bin/env python3
"""Build the explanation pages from one source.

Inputs:  core/matrix.yaml, core/matrix.de.yaml, core/guardrails.yaml, core/guide.en.md, core/guide.de.md
Outputs: docs/guide.md, docs/leitfaden.md, docs/index.html,
         the generated GUARDRAILS block in tools/ks_check.py

docs/index.html is a single file: no external requests, no tracking, works offline.
Usage: python3 scripts/build_docs.py [--check]
  --check  exit 1 if the generated files differ from what is committed.
"""
import html, json, pathlib, re, sys
import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
CORE, DOCS = ROOT / "core", ROOT / "docs"
UI = {
    "en": {"level": "Level", "label": "Label", "definition": "Definition", "examples": "Examples",
           "reversibility": "Reversibility", "ai": "AI does", "human": "Human does", "when": "When",
           "control": "Control", "title": "KS Kompass guide", "pick": "Pick a level",
           "result": "What this means", "mode": "Working mode", "over": "exceeds the cap for",
           "cap": "Cap", "note": "The compass classifies. It does not check, certify or attest anything.",
           "local": "Local file, no external requests.", "g_effect": "Effect",
           "grid": "Which delegation fits which criticality", "ok": "allowed", "cond": "only with complete guardrails and proven record",
           "no": "above the cap", "gridnote": "Without machine-readable guardrails every row ends at S2. Click a cell to see what it means."},
    "de": {"level": "Stufe", "label": "Name", "definition": "Bedeutung", "examples": "Beispiele",
           "reversibility": "Umkehrbarkeit", "ai": "KI macht", "human": "Mensch macht", "when": "Wann",
           "control": "Maßnahme", "title": "KS Kompass Leitfaden", "pick": "Stufe wählen",
           "result": "Was das bedeutet", "mode": "Arbeitsweise", "over": "überschreitet die Obergrenze für",
           "cap": "Obergrenze", "note": "Der Kompass stuft ein. Er prüft, zertifiziert und bescheinigt nichts.",
           "local": "Lokale Datei, keine externen Abrufe.", "g_effect": "Wirkung",
           "grid": "Welche Delegation zu welcher Kritikalität passt", "ok": "erlaubt", "cond": "nur mit vollständigen Leitplanken und Nachweis",
           "no": "über der Obergrenze", "gridnote": "Ohne maschinenlesbare Leitplanken endet jede Zeile bei S2. Ein Klick auf ein Feld zeigt, was es bedeutet."},
}


def keys(d, prefix=""):
    out = set()
    if isinstance(d, dict):
        for k, v in d.items():
            out.add(prefix + str(k))
            out |= keys(v, prefix + str(k) + ".")
    return out


def load():
    en = yaml.safe_load((CORE / "matrix.yaml").read_text(encoding="utf-8"))
    de = yaml.safe_load((CORE / "matrix.de.yaml").read_text(encoding="utf-8"))
    de.setdefault("classification_rules", en["classification_rules"])
    de.setdefault("delegation_rules", en["delegation_rules"])
    missing = keys(en) - keys(de)
    extra = keys(de) - keys(en)
    if missing or extra:
        sys.exit(f"matrix.de.yaml out of sync. missing: {sorted(missing)} extra: {sorted(extra)}")
    return {"en": en, "de": de}


def load_guardrails():
    return yaml.safe_load((CORE / "guardrails.yaml").read_text(encoding="utf-8"))


def guardrails_block(m, g):
    """Data block for tools/ks_check.py, which uses the standard library only."""
    levels = {}
    for lang in ("en", "de"):
        mm = m[lang]
        levels[lang] = {
            "criticality": {k: v["label"] for k, v in mm["criticality"].items()},
            "delegation": {s: {"label": v["label"], "ai_role": v["ai_role"], "human_role": v["human_role"]}
                           for s, v in mm["delegation"].items()},
            "review": {k: mm["matrix"]["review"][k] for k in ("K1", "K2", "K3")},
            "tests": {k: mm["matrix"]["tests"][k] for k in ("K1", "K2", "K3")},
        }
    data = {"claude_code": g["claude_code"], "github_ruleset": g["github_ruleset"],
            "text": g["text"], "levels": levels}
    body = json.dumps(data, ensure_ascii=False, indent=1, sort_keys=True)
    assert '"""' not in body
    return 'GUARDRAILS = json.loads(r"""' + body + '""")\n'


BEGIN, END = "# BEGIN GENERATED GUARDRAILS", "# END GENERATED GUARDRAILS"


def render_tool(m, g):
    path = ROOT / "tools" / "ks_check.py"
    text = path.read_text(encoding="utf-8")
    head, rest = text.split(BEGIN, 1)
    first, rest = rest.split("\n", 1)
    _, tail = rest.split(END, 1)
    return path, head + BEGIN + first + "\n" + guardrails_block(m, g) + END + tail


def table(head, rows):
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    out += ["| " + " | ".join(r) + " |" for r in rows]
    return "\n".join(out)


def blocks(m, lang):
    t = UI[lang]
    k = table([t["level"], t["label"], t["definition"], t["examples"], t["reversibility"]],
              [[f"**{lv}**", v["label"], v["definition"], ", ".join(v["examples"]), v["reversibility"]]
               for lv, v in m["criticality"].items()])
    s = table([t["level"], t["label"], t["ai"], t["human"], t["when"]],
              [[f"**{lv}**", v["label"], v["ai_role"], v["human_role"], v["when"]]
               for lv, v in m["delegation"].items()])
    mx = table([t["control"], "K1", "K2", "K3"],
               [[v["label"], v["K1"], v["K2"], v["K3"]] for v in m["matrix"].values()])
    return {"levels_k": k, "levels_s": s, "matrix": mx}


def guardrails_md(m, g, lang):
    t, u, cc = g["text"][lang], UI[lang], g["claude_code"]
    s_rows = [[f"**{s}**", m["delegation"][s]["label"], t[s],
               ", ".join(f"`{r}`" for r in cc[s]["ask"]) or "-",
               ", ".join(f"`{r}`" for r in cc[s]["allow"]) or "-"] for s in ("S1", "S2", "S3", "S4")]
    k_rows = [[f"**{k}**", m["criticality"][k]["label"], t[k]] for k in ("K1", "K2", "K3")]
    return "\n\n".join([
        t["intro"],
        f"### {t['s_head']}",
        table([u["level"], u["label"], u["g_effect"], "ask", "allow"], s_rows),
        t["always"],
        f"### {t['k_head']}",
        table([u["level"], u["label"], u["g_effect"]], k_rows),
        t["k_always"],
        t["limits"],
        t["files"],
    ])


def render_md(lang, m, g):
    text = (CORE / f"guide.{lang}.md").read_text(encoding="utf-8")
    parts = blocks(m, lang)
    parts["guardrails"] = guardrails_md(m, g, lang)
    for name, block in parts.items():
        text = text.replace("{{" + name + "}}", block)
    left = re.findall(r"\{\{\w+\}\}", text)
    if left:
        sys.exit(f"unknown placeholders in guide.{lang}.md: {left}")
    head = (f"<!-- Generated by scripts/build_docs.py from core/guide.{lang}.md and the matrix. "
            "Do not edit by hand. -->\n")
    return head + text


# Minimal Markdown to HTML: headings, paragraphs, lists, tables, bold, inline code.
def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    return s


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def md_to_html(md, lang):
    lines = [l for l in md.splitlines() if not l.startswith("<!--")]
    out, i = [], 0
    while i < len(lines):
        l = lines[i]
        if not l.strip():
            i += 1
            continue
        h = re.match(r"(#{1,3}) (.*)", l)
        if h:
            n = len(h.group(1))
            if n == 1:
                i += 1
                continue  # page title is in the header
            out.append(f'<h{n} id="{lang}-{slug(h.group(2))}">{inline(h.group(2))}</h{n}>')
            i += 1
            continue
        if l.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append([c.strip() for c in lines[i].strip("|").split("|")])
                i += 1
            head, body = rows[0], rows[2:]
            t = ["<table><thead><tr>" + "".join(
                (f'<th class="k{c[1]}">' if re.fullmatch(r"K[1-3]", c) else "<th>") + f"{inline(c)}</th>" for c in head) + "</tr></thead><tbody>"]
            for r in body:
                rid = re.sub(r"\*", "", r[0])
                anchor = f' id="{lang}-{rid.lower()}"' if re.fullmatch(r"[KS]\d", rid) else ""
                t.append(f"<tr{anchor}>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>")
            out.append("".join(t) + "</tbody></table>")
            continue
        if re.match(r"(- |\d+\. )", l):
            tag = "ol" if l[0].isdigit() else "ul"
            items = []
            while i < len(lines) and re.match(r"(- |\d+\. )", lines[i]):
                items.append(re.sub(r"^(- |\d+\. )", "", lines[i]))
                i += 1
            out.append(f"<{tag}>" + "".join(f"<li>{inline(x)}</li>" for x in items) + f"</{tag}>")
            continue
        para = []
        while i < len(lines) and lines[i].strip() and not re.match(r"(#|\||- |\d+\. )", lines[i]):
            para.append(lines[i])
            i += 1
        out.append(f"<p>{inline(' '.join(para))}</p>")
    return "\n".join(out)


def mode_text(m, lang):
    return {lv: v["ai_role"] + " " + v["human_role"] for lv, v in m["delegation"].items()}


CSS = """
:root{--fg:#1d2430;--muted:#5b6575;--line:#d8dde5;--bg:#fff;--soft:#f3f5f8;--accent:#1f5f8b;--warn:#a33a1d;
--ok:#cfe9d6;--stripe:rgba(255,255,255,.35);--cond:#f6dfa4;--no:#e9ecf0;--k1:#3f9b5b;--k2:#d39b1e;--k3:#c2452d}
@media (prefers-color-scheme:dark){:root{--fg:#e6e9ee;--muted:#9aa4b2;--line:#34404f;--bg:#141a21;--soft:#1c242e;--accent:#6fb0dd;--warn:#ff8f6b;
--ok:#1f4a2e;--stripe:rgba(255,255,255,.06);--cond:#5a4813;--no:#232b35;--k1:#5cc47e;--k2:#e6b43c;--k3:#ef6a4f}}
*{box-sizing:border-box}body{margin:0;font:16px/1.55 system-ui,-apple-system,Segoe UI,sans-serif;color:var(--fg);background:var(--bg)}
header{border-bottom:1px solid var(--line);padding:16px 24px;display:flex;gap:16px;align-items:center;justify-content:space-between;flex-wrap:wrap}
header h1{font-size:20px;margin:0}main{max-width:980px;margin:0 auto;padding:8px 24px 48px}
.lang button,.picker button{font:inherit;border:1px solid var(--line);background:var(--soft);color:var(--fg);padding:4px 10px;border-radius:6px;cursor:pointer}
.lang button[aria-pressed=true],.picker button[aria-pressed=true]{background:var(--accent);border-color:var(--accent);color:#fff}
h2{margin-top:40px;font-size:22px}h3{font-size:17px;margin-top:24px}
table{border-collapse:collapse;width:100%;margin:12px 0;font-size:14.5px}th,td{border:1px solid var(--line);padding:6px 8px;text-align:left;vertical-align:top}
th{background:var(--soft)}tr:target{outline:2px solid var(--accent)}code{background:var(--soft);padding:1px 4px;border-radius:4px}
.tool{border:1px solid var(--line);border-radius:10px;padding:16px;margin:20px 0;background:var(--soft)}
.picker{display:flex;gap:8px;flex-wrap:wrap;margin:6px 0}.picker span{min-width:24px;font-weight:600;align-self:center}
.warn{color:var(--warn);font-weight:600}.foot{color:var(--muted);font-size:13px;margin-top:40px;border-top:1px solid var(--line);padding-top:12px}
.grid-wrap{margin:0 0 16px}.grid{display:grid;grid-template-columns:110px repeat(4,1fr);gap:6px;margin:10px 0}
.colh,.rowh{display:flex;flex-direction:column;justify-content:center;padding:6px 8px;font-size:14px}.colh{text-align:center}
.rowh{border-left:6px solid;background:var(--bg);border-radius:6px}.rowh.k1{border-color:var(--k1)}.rowh.k2{border-color:var(--k2)}.rowh.k3{border-color:var(--k3)}
.colh small,.rowh small{color:var(--muted)}
.cell{font:inherit;border:2px solid transparent;border-radius:8px;padding:10px 6px;cursor:pointer;display:flex;flex-direction:column;align-items:center;gap:2px;color:var(--fg);min-height:64px}
.cell small{font-size:12px;line-height:1.25;text-align:center}
.cell.ok{background:var(--ok)}.cell.cond{background:var(--cond);background-image:repeating-linear-gradient(45deg,transparent 0 6px,var(--stripe) 6px 9px)}.cell.no{background:var(--no);color:var(--muted)}
.cell[aria-pressed=true]{border-color:var(--accent);box-shadow:0 0 0 2px var(--accent)}
.lg{display:inline-block;width:14px;height:14px;border-radius:3px;vertical-align:-2px;margin:0 4px 0 10px}.lg.ok{background:var(--ok)}.lg.cond{background:var(--cond)}.lg.no{background:var(--no)}
.legend{font-size:13px;color:var(--muted);margin:4px 0}
th.k1{box-shadow:inset 0 -4px var(--k1)}th.k2{box-shadow:inset 0 -4px var(--k2)}th.k3{box-shadow:inset 0 -4px var(--k3)}
@media (max-width:600px){.grid{grid-template-columns:64px repeat(4,1fr);gap:4px}.cell small{font-size:10.5px}}
[data-lang]{display:none}body.en [data-lang=en],body.de [data-lang=de]{display:block}
"""

JS = """
const D=JSON.parse(document.getElementById('ks-data').textContent);
let lang=(location.hash.match(/^#(en|de)/)||[])[1]||((navigator.language||'en').startsWith('de')?'de':'en');
let K='K2',S='S2';
const hm=location.hash.match(/(K[1-3]|S[1-4])/gi)||[];
hm.forEach(x=>{x=x.toUpperCase();if(x[0]==='K')K=x;else S=x;});
function setLang(l){lang=l;document.body.className=l;document.documentElement.lang=l;
document.querySelectorAll('.lang button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.l===l));render();}
function render(){const m=D[lang],t=D.ui[lang];
document.querySelectorAll('.picker button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.v===K||b.dataset.v===S));
document.querySelectorAll('.cell').forEach(b=>b.setAttribute('aria-pressed',b.dataset.k===K&&b.dataset.s===S));
const capNum=+m.matrix.max_delegation[K].match(/S(\\d)/)[1];const sNum=+S[1];
let h='<h3>'+t.result+': '+K+' ('+m.criticality[K].label+') × '+S+' ('+m.delegation[S].label+')</h3>';
h+='<p>'+esc(m.criticality[K].definition)+'</p>';
if(sNum>capNum){h+='<p class="warn">'+S+' '+t.over+' '+K+'. '+t.cap+': '+esc(m.matrix.max_delegation[K])+'</p>';}
h+='<p><strong>'+t.mode+' '+S+':</strong> '+esc(D.mode[lang][S])+'</p><table><tbody>';
for(const [k,v] of Object.entries(m.matrix)){h+='<tr><th>'+esc(v.label)+'</th><td>'+esc(v[K])+'</td></tr>';}
document.querySelectorAll('.ks-result').forEach(e=>e.innerHTML=h+'</tbody></table>');}
function esc(s){return String(s).replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));}
document.querySelectorAll('.lang button').forEach(b=>b.onclick=()=>setLang(b.dataset.l));
document.querySelectorAll('.picker button').forEach(b=>b.onclick=()=>{if(b.dataset.v[0]==='K')K=b.dataset.v;else S=b.dataset.v;render();});
document.querySelectorAll('.cell').forEach(b=>b.onclick=()=>{K=b.dataset.k;S=b.dataset.s;render();});
setLang(lang);
"""


def cell_state(cap_text, s):
    nums = [int(x) for x in re.findall(r"S(\d)", cap_text)]
    if s <= nums[0]:
        return "ok"
    if s in nums[1:]:
        return "cond"
    return "no"


def grid_html(m, lang):
    t = UI[lang]
    rows = []
    for k in ("K3", "K2", "K1"):
        c = m["criticality"][k]
        cap = m["matrix"]["max_delegation"][k]
        cells = "".join(
            f'<button class="cell {cell_state(cap, i)}" data-k="{k}" data-s="S{i}" '
            f'title="{k} × S{i}: {t[cell_state(cap, i)]}">'
            f'<b>S{i}</b><small>{t[cell_state(cap, i)]}</small></button>'
            for i in (1, 2, 3, 4))
        rows.append(f'<div class="rowh k{k[1]}"><b>{k}</b><small>{html.escape(c["label"])}</small></div>{cells}')
    head = '<div></div>' + "".join(
        f'<div class="colh"><b>S{i}</b><small>{html.escape(m["delegation"][f"S{i}"]["label"])}</small></div>' for i in (1, 2, 3, 4))
    legend = "".join(f'<span class="lg {x}"></span>{t[x]} ' for x in ("ok", "cond", "no"))
    return (f'<figure class="grid-wrap"><figcaption><strong>{t["grid"]}</strong></figcaption>'
            f'<div class="grid">{head}{"".join(rows)}</div>'
            f'<p class="legend">{legend}</p><p class="legend">{t["gridnote"]}</p></figure>')


def render_html(md, m):
    data = {"en": m["en"], "de": m["de"], "ui": UI, "mode": {l: mode_text(m[l], l) for l in ("en", "de")}}
    parts = []
    for lang in ("en", "de"):
        t = UI[lang]
        tool = (f'<div class="tool">{grid_html(m[lang], lang)}<strong>{t["pick"]}</strong>'
                '<div class="picker"><span>K</span>' + "".join(f'<button data-v="K{i}">K{i}</button>' for i in (1, 2, 3)) +
                '</div><div class="picker"><span>S</span>' + "".join(f'<button data-v="S{i}">S{i}</button>' for i in (1, 2, 3, 4)) +
                '</div><div class="ks-result"></div></div>')
        body = md_to_html(md[lang], lang)
        # place the interactive picker right before the matrix section
        body = re.sub(r'(<h2 id="' + lang + r'-(the-matrix|die-matrix)[^"]*">)', tool.replace("\\", "\\\\") + r"\1", body, count=1)
        parts.append(f'<section data-lang="{lang}"><h1>{t["title"]}</h1>{body}'
                     f'<p class="foot">{t["note"]} {t["local"]}</p></section>')
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="referrer" content="no-referrer">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'">
<title>KS Kompass</title><style>{CSS}</style></head>
<body class="en"><header><strong>KS Kompass</strong><div class="lang"><button data-l="en">EN</button> <button data-l="de">DE</button></div></header>
<main>{''.join(parts)}</main>
<script type="application/json" id="ks-data">{json.dumps(data, ensure_ascii=False).replace("</", "<\\/")}</script>
<script>{JS}</script></body></html>
"""


def main():
    m = load()
    g = load_guardrails()
    md = {l: render_md(l, m[l], g) for l in ("en", "de")}
    tool_path, tool_text = render_tool(m, g)
    outputs = {
        tool_path: tool_text,
        DOCS / "guide.md": md["en"],
        DOCS / "leitfaden.md": md["de"],
        DOCS / "index.html": render_html(md, m),
    }
    if "--check" in sys.argv:
        stale = [str(p.relative_to(ROOT)) for p, c in outputs.items()
                 if not p.exists() or p.read_text(encoding="utf-8") != c]
        if stale:
            sys.exit(f"stale, run scripts/build_docs.py: {stale}")
        print("docs up to date")
        return
    DOCS.mkdir(exist_ok=True)
    for p, c in outputs.items():
        p.write_text(c, encoding="utf-8")
        print("wrote", p.relative_to(ROOT))


if __name__ == "__main__":
    main()
