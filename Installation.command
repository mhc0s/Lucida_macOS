#!/bin/bash
# macOS Terminal launcher (also runnable with: bash INSTALL_ONCE.command)
ROOT="$(cd "$(dirname "$0")" && pwd)"
export PYTHONUTF8=1 PYTHONIOENCODING=utf-8
bash "$ROOT/scripts/setup.sh"
code=$?
echo
printf 'Installer exit code: %s\n' "$code"
if [[ -t 0 ]]; then read -r -p 'Press Return to close this window...' _; fi
exit "$code"
