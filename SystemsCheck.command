#!/bin/bash
ROOT="$(cd "$(dirname "$0")" && pwd)"
export PYTHONUTF8=1 PYTHONIOENCODING=utf-8
bash "$ROOT/scripts/check_mac.sh"
code=$?
if [[ -t 0 ]]; then read -r -p 'Press Return to close...' _; fi
exit "$code"
