#!/usr/bin/env bash
# Build the Spec Kit release asset: extension.yml at the archive root.
# Usage: scripts/package_speckit.sh  -> dist/ks-kompass-<version>.zip and .sha256
set -euo pipefail
cd "$(dirname "$0")/.."
if python3 -c 'import yaml' 2>/dev/null; then python3 scripts/build_docs.py --check; fi
python3 -m unittest discover -s tests -q
version=$(sed -n 's/^  version: "\(.*\)"/\1/p' spec-kit/extension.yml | head -1)
stage=$(mktemp -d 2>/dev/null || mktemp -d -t ks-kompass)
cp -r spec-kit/. "$stage/"
cp core/matrix.yaml core/questions.yaml LICENSE NOTICE "$stage/"
mkdir -p "$stage/scripts"
cp tools/ks_check.py "$stage/scripts/ks-check.py"
mkdir -p "$stage/docs"
cp docs/guide.md docs/leitfaden.md docs/index.html "$stage/docs/"
mkdir -p dist
out="dist/ks-kompass-${version}.zip"
rm -f "$out"
(cd "$stage" && zip -qr - .) > "$out"
if command -v sha256sum >/dev/null; then sha256sum "$out"; else shasum -a 256 "$out"; fi | tee "$out.sha256"
# Stable asset name for https://github.com/MiLoe255/ks-kompass/releases/latest/download/ks-kompass.zip
cp "$out" dist/ks-kompass.zip
rm -rf "$stage"
