#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [[ -d "${SCRIPT_DIR}/.venv" ]]; then
    echo "El entorno .venv ya existe."
else
    python -m venv "${SCRIPT_DIR}/.venv"
    echo ".venv creado."
fi

cat <<'EOF'
Activa el entorno con:
  source .venv/bin/activate      # Unix
  .venv\Scripts\Activate.ps1     # PowerShell
EOF
