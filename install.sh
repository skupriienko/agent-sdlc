#!/usr/bin/env bash
# One-liner installer for agent-sdlc
set -euo pipefail

echo "==> Installing agent-sdlc in editable mode..."
python3 -m pip install --upgrade pip
python3 -m pip install -e .

echo "==> Verifying installation of sdlc..."
sdlc --help >/dev/null

echo "==> Installation complete! Run 'sdlc --help' to get started."
