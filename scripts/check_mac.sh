#!/bin/bash
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
source "$ROOT/scripts/common.sh"
echo 'Lucida macOS Kit - diagnostics'
echo "OS: $(uname -s) $(uname -r) / $(uname -m)"
echo "Shell: ${SHELL:-unknown}"
for name in python3.12 python3.13 python3.11 python3.10 python3; do
  if command -v "$name" >/dev/null 2>&1; then
    p="$(command -v "$name")"
    printf '%-12s %s: ' "$name" "$p"
    "$p" --version 2>&1 || true
  fi
done
if PYTHON="$(find_python)"; then
  echo "Chosen system Python: $PYTHON"
else
  echo 'No compatible Python available. Recommended: brew install python@3.12'
fi
PY="$ROOT/.venv/bin/python"
if [[ -x "$PY" ]]; then
  echo
  echo 'Isolated environment:'
  "$PY" --version
  "$PY" -m pip --version || true
  "$PY" -m pip show lucidadl | grep -E '^(Name|Version):' || true
  echo 'Playwright browser installations:'
  "$PY" -m playwright install --list || true
  echo 'UTF-8 stdout test:'
  "$PY" -c 'import sys; print(sys.stdout.encoding); print("⌭ ’ 中")' || true
else
  echo 'Local .venv not installed yet.'
fi
