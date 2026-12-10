#!/bin/bash
set -e
cd "$(dirname "$0")"
PYTHON="./.venv/bin/python"
if [[ ! -x "$PYTHON" ]]; then
  echo "Lucida kit's Python environment was not found."
  echo "Please run: bash ./INSTALL_ONCE.command"
  exit 1
fi
if ! "$PYTHON" -c 'import mutagen' >/dev/null 2>&1; then
  echo "Installing Mutagen metadata editor dependency in the local Lucida environment..."
  "$PYTHON" -m pip install mutagen
fi
"$PYTHON" "scripts/edit_audio_tags.py" --interactive
printf '\nPress Return to close...'
read -r _
