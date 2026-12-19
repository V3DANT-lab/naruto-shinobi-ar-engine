#!/usr/bin/env bash
# Setup only: create .venv and install dependencies (no launch).
set -e
cd "$(dirname "$0")"

PY=python3
if ! command -v "$PY" >/dev/null 2>&1; then PY=python; fi

if [ ! -d ".venv" ]; then
    echo "[naruto] creating virtual environment (.venv)..."
    "$PY" -m venv .venv
fi

if [ ! -x ".venv/bin/pip" ]; then
    echo "[naruto] bootstrapping pip..."
    curl -sS https://bootstrap.pypa.io/get-pip.py -o /tmp/get-pip.py
    .venv/bin/python /tmp/get-pip.py -q
fi

.venv/bin/pip install --upgrade pip >/dev/null 2>&1 || true
.venv/bin/pip install -q -r requirements.txt
echo "[naruto] environment ready. Launch with: ./run.sh   or: source .venv/bin/activate && python main.py"
