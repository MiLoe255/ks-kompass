#!/usr/bin/env bash
# Build the Spec Kit release asset: extension.yml at the archive root.
# Usage: scripts/package_speckit.sh  -> dist/ks-kompass-<version>.zip and .sha256
set -euo pipefail
cd "$(dirname "$0")/.."
version=$(sed -n 's/^  version: "\(.*\)"/\1/p' spec-kit/extension.yml | head -1)
stage=$(mktemp -d)
cp -r spec-kit/. "$stage/"
cp core/matrix.yaml core/questions.yaml LICENSE NOTICE "$stage/"
mkdir -p dist
out="dist/ks-kompass-${version}.zip"
rm -f "$out"
(cd "$stage" && zip -qr - .) > "$out"
sha256sum "$out" | tee "$out.sha256"
rm -rf "$stage"
