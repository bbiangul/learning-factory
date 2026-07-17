#!/usr/bin/env bash
# Thin wrapper around scripts/setup.py — the hardware-aware bootstrap.
#
#   ./setup.sh                 # AUTO: detect -> pick -> install -> download -> config
#   ./setup.sh --list          # show models this box can run
#   ./setup.sh --model Qwen/Qwen2.5-3B-Instruct --device mps
#   ./setup.sh --runtime stub --no-download --yes
#
# Prefers the repo virtualenv (.venv) if it exists; otherwise falls back to
# python3 (the script will offer to create the venv for you).
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [ -x "$HERE/.venv/bin/python" ]; then
  PY="$HERE/.venv/bin/python"
elif command -v python3 >/dev/null 2>&1; then
  PY="python3"
else
  echo "ERROR: no python3 found on PATH. Install Python 3.11+ first (see docs/INSTALL.md)." >&2
  exit 1
fi

exec "$PY" "$HERE/scripts/setup.py" "$@"
