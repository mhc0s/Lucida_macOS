#!/bin/bash
set -u
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SCRIPT_DIR/common.sh"
ROOT="$(kit_root)"
VENV="$ROOT/.venv"
VENV_PY="$VENV/bin/python"
CLI="$VENV/bin/lucidadl"
export PYTHONUTF8=1 PYTHONIOENCODING=utf-8

printf '\n=====================================================\n'
printf ' Lucida_macOS v1.1\n'
printf '=====================================================\n'
printf 'Folder: %s\n' "$ROOT"
printf 'Architecture: %s\n' "$(uname -m)"
check_mac || exit 2

if [[ -x "$VENV_PY" ]] && ! python_usable "$VENV_PY"; then
  BACKUP="$ROOT/.venv_incompatible_$(date +%Y%m%d_%H%M%S)_$$"
  echo "Found incompatible virtual environment; preserving as: $BACKUP"
  mv "$VENV" "$BACKUP" || exit 2
fi
if [[ ! -x "$VENV_PY" ]]; then
  if ! PYTHON="$(find_python)"; then
    echo
    echo 'Python 3.10+ not found. Python 3.12 is recommended.'
    echo 'If Homebrew is installed, run: brew install python@3.12'
    echo 'Or download the native macOS installer from https://www.python.org/downloads/macos/'
    echo 'Open a new Terminal window, then rerun INSTALL_ONCE.command.'
    exit 2
  fi
  echo "Using: $PYTHON"
  "$PYTHON" --version
  echo 'Creating a new isolated .venv...'
  "$PYTHON" -m venv "$VENV" || { echo 'Failed to create virtual environment.' >&2; exit 3; }
fi

"$VENV_PY" -m pip --version >/dev/null 2>&1 || {
    echo 'Repairing pip in local environment...'
    "$VENV_PY" -m ensurepip --upgrade || exit 3
}
echo 'Installing/updating lucidadl from PyPI (does not modify system Python)...'
"$VENV_PY" -m pip --disable-pip-version-check install --upgrade lucidadl || exit 4
if [[ ! -x "$CLI" ]]; then echo 'lucidadl executable not created.' >&2; exit 4; fi

# Playwright is installed as a package dependency; its Chromium binary is separate.
echo 'Installing the matching Chromium browser used by Playwright...'
"$VENV_PY" -m playwright install chromium || {
  echo 'Chromium setup failed. Run REPAIR_BROWSER.command after checking the network.' >&2
  exit 5
}

# Sync the output folder before interactive access setup.
"$VENV_PY" "$ROOT/scripts/launcher.py" --sync-only || {
  echo 'Could not set the music directory; check folder permissions.' >&2; exit 6;
}
echo
echo 'Preparing Lucida browser access. A Chromium window may appear.'
"$CLI" setup
SETUP_CODE=$?
if [[ $SETUP_CODE -ne 0 ]]; then
  echo
  echo 'Package and Chromium installed, but Lucida access setup did not complete.'
  echo 'Try REPAIR_BROWSER.command or menu option 8 when connectivity is available.'
  exit "$SETUP_CODE"
fi
printf '\nSetup completed. For future use run START_LUCIDA.command.\n'
exit 0
