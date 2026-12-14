# KS Kompass Leitfaden

## Das Problem in drei Sätzen

KI-Agenten schreiben inzwischen einen großen Teil des Codes, doch die meisten Teams prüfen jede Änderung gleich. So geht Aufmerksamkeit an harmlose Änderungen verloren, und für die, die Geld, Daten oder Vertrauen kosten können, bleibt zu wenig. Der KS Kompass gibt jedem Feature zwei Stufen, Kritikalität K und KI-Delegation S, und richtet Review, Tests und Freigabe danach aus.

Der Kompass stuft ein. Er prüft, zertifiziert und bescheinigt nichts.

## Achse K: Kritikalität

K ist eine Eigenschaft des Ergebnisses. Die Frage lautet: Was passiert, wenn es schiefgeht, und lässt es sich rückgängig machen?

{{levels_k}}

Eingestuft wird nach Schaden, nicht nach Aufwand. Im Zweifel eine Stufe höher. Es ist eine Entscheidung von einer Minute, keine Begutachtung.

## Achse S: KI-Delegation

S ist eine Eigenschaft der Aufgabe. Sie beschreibt, wie viel Selbständigkeit sich die KI bei dieser Art Arbeit in dieser Codebasis verdient hat. Das Bild ist eine Teamleitung mit einem neuen Teammitglied: erst anweisen, dann coachen, dann unterstützen, und erst bei nachgewiesener Verlässlichkeit delegieren.

{{levels_s}}

Selbständigkeit wird verdient, nicht vorausgesetzt. Herabstufen ist immer erlaubt. Ohne maschinenlesbare Leitplanken (Regeldatei für Agenten, Contracts, automatisierte Tests, CI-Prüfungen, Secret-Scan) ist S2 die Obergrenze, unabhängig von K.

## Die Matrix: was jede K-Stufe verlangt

Jede Stufe enthält die Anforderungen der Stufen darunter.

{{matrix}}

## Leitplanken

{{guardrails}}

## Häufige Fragen

### Warum S2, obwohl wir erfahren sind?

S misst die Verlässlichkeit der KI bei dieser Art Arbeit, nicht die Erfahrung des Teams. Auch ein erfahrenes Team ohne Tests, CI oder Secret-Scan hat keine maschinelle Prüfung, die Fehler eines Agenten auffängt. Leitplanken ergänzen, einige verlässliche Ergebnisse sammeln, dann S anheben.

### Darf ich herabstufen?

S darf immer gesenkt werden, ohne Begründung. K darf gesenkt werden, wenn der Schaden wirklich kleiner ist als vorgeschlagen. Die Begründung gehört ins Protokoll. Lässt sich eine K3-Wirkung nicht ausschließen, bleibt es K3.

### Was, wenn wir uns nicht einig sind?

Vorerst die höhere Stufe nehmen und beide Sichten unter der Begründung ins Protokoll schreiben. Wer freigibt, entscheidet. Uneinigkeit über K heißt meist, dass die Spezifikation noch nicht sagt, wer und was betroffen ist. Dann zuerst die Spezifikation klären.

### Ersetzt das ein Review?

Nein. Der Kompass legt fest, wie tief das Review sein muss und wer es macht. Das Review selbst bleibt bei Menschen und bei K3 zusätzlich bei einem unabhängigen zweiten KI-Review.

### Was sieht der Kompass nicht?

Er liest die Spezifikation und das Repository. Er sieht keine Kundenverträge, keine regulatorischen Pflichten, keine Laufzeiteinstellungen, keinen Branchschutz auf dem Server und nicht, was die Reviewer tatsächlich können. Was er nicht sehen kann, steht als „hier nicht prüfbar“ im Bericht, nie als erfüllt.

## Für Leitungen: den Bericht lesen

Der Bericht auf einer Seite nennt je Feature die Stufe (K und S), jede geforderte Maßnahme als erfüllt, fehlend oder hier nicht prüfbar, und wer eine Lücke akzeptiert hat. Diese Reihenfolge hilft:

1. **Stufe.** Passt K zu dem, was das Feature berührt? Liegt S auf oder unter der Obergrenze?
2. **Fehlend.** Jede fehlende Maßnahme braucht eine Aufgabe oder eine namentlich genannte Person, die die Lücke akzeptiert.
3. **Hier nicht prüfbar.** Das braucht einen Blick außerhalb des Repositorys, etwa auf Branchschutz oder einen zweiten Reviewer.
4. **Offene Bestätigungen.** Ein Protokoll mit `Confirmed-by: pending` hat noch niemand bestätigt.

Der Bericht stuft ein und listet auf. Er prüft, zertifiziert und bescheinigt nichts.
