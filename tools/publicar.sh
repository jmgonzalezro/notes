#!/usr/bin/env bash
# Publica los artículos del cuaderno en la web personal (flujo local).
# Mismo resultado que la action de GitHub, pero desde tu máquina: reutiliza
# personal_site/.env para las credenciales de PythonAnywhere.
#
# Uso:
#   tools/publicar.sh                # mensaje por defecto
#   tools/publicar.sh "mi mensaje"   # mensaje del commit
set -euo pipefail

cd "$(dirname "$0")/.."

WEB_DIR="${NOTES_WEB_DIR:-$HOME/projects/personal_site}"

[[ -d "$WEB_DIR" ]] || { echo "ERROR: no encuentro $WEB_DIR" >&2; exit 1; }
[[ -f "$WEB_DIR/.env" ]] || { echo "ERROR: falta $WEB_DIR/.env (copia .env.example y rellénalo)" >&2; exit 1; }

# Trae lo que haya subido la action para que el push local no se rechace.
git -C "$WEB_DIR" pull --rebase --autostash -q origin main

python3 tools/build_posts.py --out dist --sync "$WEB_DIR/posts"

"$WEB_DIR/scripts/deploy.sh" "${1:-pub desde notes $(date +%F)}"
