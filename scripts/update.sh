#!/bin/bash
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PY="$ROOT/.venv/bin/python"
if [[ ! -x "$PY" ]]; then
  echo 'Local Python environment missing; run INSTALL_ONCE.command.' >&2
  exit 2
fi
"$PY" -m pip --disable-pip-version-check install --upgrade lucidadl || exit 3
# A newer Playwright version may need a new Chromium build.
"$PY" -m playwright install chromium || {
 echo 'App updated but Chromium installation failed. Run REPAIR_BROWSER.command.' >&2
 exit 4
}
echo 'Lucida updated. Your settings and saved playlists were not modified.'
