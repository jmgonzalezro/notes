#!/usr/bin/env bash
# Recopila los artículos con `publish: true` en dist/.
# Uso: tools/collect-published.sh  (local o en GitHub Actions)
set -euo pipefail

cd "$(dirname "$0")/.."

rm -rf dist
mkdir -p dist

count=0
for f in articulos/*.md; do
  [ -e "$f" ] || continue
  if grep -qE '^publish:[[:space:]]*true[[:space:]]*$' "$f"; then
    cp "$f" dist/
    count=$((count + 1))
  fi
done

echo "Artículos con publish: true → dist/ ($count)"
