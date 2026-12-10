#!/bin/bash
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PY="$ROOT/.venv/bin/python"
CLI="$ROOT/.venv/bin/lucidadl"
if [[ ! -x "$PY" || ! -x "$CLI" ]]; then
  echo 'Lucida is not installed. Run INSTALL_ONCE.command.' >&2
  exit 2
fi
export PYTHONUTF8=1 PYTHONIOENCODING=utf-8
"$PY" -m playwright install chromium || exit 3
"$CLI" setup
