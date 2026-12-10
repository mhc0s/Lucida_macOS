#!/bin/bash
# Shared shell helpers; do not execute directly.
kit_root() { cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd; }
python_usable() {
  "$1" -c 'import sys; sys.exit(0 if (3, 10) <= sys.version_info[:2] < (3, 15) else 1)' >/dev/null 2>&1
}
find_python() {
  local name path
  # Prefer Python 3.12 for stable dependency compatibility, then alternatives.
  for name in python3.12 python3.13 python3.11 python3.10 python3.14 python3; do
    for path in "/opt/homebrew/bin/$name" "/usr/local/bin/$name"; do
      if [[ -x "$path" ]] && python_usable "$path"; then
        printf '%s\n' "$path"; return 0
      fi
    done
    if command -v "$name" >/dev/null 2>&1; then
      path="$(command -v "$name")"
      if python_usable "$path"; then printf '%s\n' "$path"; return 0; fi
    fi
  done
  return 1
}
check_mac() {
  if [[ "$(uname -s)" != Darwin ]]; then
    echo 'This kit targets macOS. Current operating system is not macOS.' >&2
    return 1
  fi
}
