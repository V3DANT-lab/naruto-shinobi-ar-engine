#!/usr/bin/env bash
# Launch the Naruto — Shinobi AR Engine.
# Usage: ./run.sh [--demo] [--camera N] [--style NAME]
set -e
cd "$(dirname "$0")"

PY=python3
if ! command -v "$PY" >/dev/null 2>&1; then PY=python; fi

if [ ! -d ".venv" ]; then
    echo "[naruto] creating virtual environment (.venv)..."
    "$PY" -m venv .venv
fi

# make pip available inside the venv
if [ ! -x ".venv/bin/pip" ]; then
    echo "[naruto] bootstrapping pip..."
    curl -sS https://bootstrap.pypa.io/get-pip.py -o /tmp/get-pip.py
    .venv/bin/python /tmp/get-pip.py -q
fi

if [ ! -f ".venv/.deps_ok" ]; then
    echo "[naruto] installing dependencies..."
    .venv/bin/pip install --upgrade pip >/dev/null 2>&1 || true
    .venv/bin/pip install -q -r requirements.txt
    touch .venv/.deps_ok
fi

exec .venv/bin/python main.py "$@"
