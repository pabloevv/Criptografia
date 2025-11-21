#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if command -v python >/dev/null 2>&1; then
    PYTHON_CMD=python
elif command -v python3 >/dev/null 2>&1; then
    PYTHON_CMD=python3
else
    echo "No se encontró Python en el PATH. Instala Python 3 y vuelve a ejecutar el script." >&2
    exit 1
fi

VENV_PY="${SCRIPT_DIR}/.venv/bin/python"
REQ_FILE="${SCRIPT_DIR}/requirements.txt"

if [[ -d "${SCRIPT_DIR}/.venv" ]]; then
    echo "El entorno .venv ya existe."
else
    "${PYTHON_CMD}" -m venv "${SCRIPT_DIR}/.venv"
    echo ".venv creado con ${PYTHON_CMD}."
fi

if [[ -f "${REQ_FILE}" ]]; then
    "${VENV_PY}" -m pip install --upgrade pip
    "${VENV_PY}" -m pip install -r "${REQ_FILE}"
    echo "Requerimientos instalados."
else
    echo "requirements.txt no encontrado en ${REQ_FILE}; omitiendo instalación."
fi

cat <<'EOF'
Activa el entorno con:
  source .venv/bin/activate      # Unix
  .venv\Scripts\Activate.ps1     # PowerShell
EOF
