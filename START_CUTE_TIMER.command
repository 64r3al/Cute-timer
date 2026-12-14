#!/bin/bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

# Prefer the packaged application when it is present beside the source.
if [ -d "$ROOT_DIR/CuteTimer.app" ]; then
    open "$ROOT_DIR/CuteTimer.app"
    exit 0
fi
if [ -d "$ROOT_DIR/dist/CuteTimer.app" ]; then
    open "$ROOT_DIR/dist/CuteTimer.app"
    exit 0
fi

PYTHON_BIN="$(command -v python3 || true)"
if [ -z "$PYTHON_BIN" ]; then
    echo "Python 3.10 or newer is required."
    echo "Install Python from https://www.python.org/downloads/macos/ and try again."
    read -r -p "Press Return to close..."
    exit 1
fi

if ! "$PYTHON_BIN" -c 'import sys; raise SystemExit(0 if sys.version_info >= (3, 10) else 1)'; then
    echo "Python 3.10 or newer is required. Please update Python 3."
    read -r -p "Press Return to close..."
    exit 1
fi

if [ ! -x ".venv/bin/python" ]; then
    echo "[1/3] Creating Cute Timer's Python environment..."
    "$PYTHON_BIN" -m venv .venv
fi

if ! .venv/bin/python -c "import PySide6" >/dev/null 2>&1; then
    echo "[2/3] Installing Cute Timer's dependencies..."
    .venv/bin/python -m pip install --disable-pip-version-check -r requirements.txt
fi

echo "[3/3] Starting Cute Timer..."
exec .venv/bin/python -m app.main
