#!/bin/bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

PYTHON_BIN="$(command -v python3 || true)"
if [ -z "$PYTHON_BIN" ]; then
    echo "Python 3.10 or newer is required. Install it from https://www.python.org/downloads/macos/."
    read -r -p "Press Return to close..."
    exit 1
fi
if ! "$PYTHON_BIN" -c 'import sys; raise SystemExit(0 if sys.version_info >= (3, 10) else 1)'; then
    echo "Python 3.10 or newer is required."
    read -r -p "Press Return to close..."
    exit 1
fi

if [ ! -x ".venv/bin/python" ]; then
    "$PYTHON_BIN" -m venv .venv
fi

.venv/bin/python -m pip install --disable-pip-version-check -r requirements-dev.txt
.venv/bin/python -m PyInstaller \
    --noconfirm --clean --windowed --onedir \
    --name CuteTimer \
    --osx-bundle-identifier com.ivx.cutetimer \
    --paths . --collect-all PySide6 app/main.py

echo "Build complete: dist/CuteTimer.app"
echo "Move the entire CuteTimer.app bundle when sharing the application."
read -r -p "Press Return to close..."
