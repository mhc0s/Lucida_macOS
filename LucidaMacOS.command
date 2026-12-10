#!/bin/bash
ROOT="$(cd "$(dirname "$0")" && pwd)"
export PYTHONUTF8=1 PYTHONIOENCODING=utf-8
if [[ ! -x "$ROOT/.venv/bin/python" ]]; then
    echo 'Lucida is not installed. Run INSTALL_ONCE.command first.'
    if [[ -t 0 ]]; then read -r -p 'Press Return to close...' _; fi
    exit 2
fi
"$ROOT/.venv/bin/python" "$ROOT/scripts/launcher.py"
code=$?
if [[ $code -ne 0 && -t 0 ]]; then read -r -p 'Press Return to close...' _; fi
exit "$code"
