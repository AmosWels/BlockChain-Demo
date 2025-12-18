#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"

PYTHON_BIN="./.venv/bin/python"

if [[ ! -x "$PYTHON_BIN" ]]; then
  python3 -m venv .venv
fi

"$PYTHON_BIN" -m pip install -r requirements.txt

echo "Starting server: http://127.0.0.1:5000"
exec "$PYTHON_BIN" app.py


