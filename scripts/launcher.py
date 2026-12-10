#!/usr/bin/env python3
"""Interactive macOS wrapper around the documented lucidadl CLI.
Uses only Python's standard library. No network is used until a CLI action runs.
"""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
SETTINGS = ROOT / "settings.json"
CLI = ROOT / ".venv" / "bin" / "lucidadl"
EXAMPLES = ROOT / "inputs" / "examples" / "Open_Air"
DEFAULT_PLAYLIST = "https://open.spotify.com/playlist/37i9dQZF1DWSYVW0BVc4a3"
DEFAULT_MUSIC = str(Path.home() / "Music" / "Lucida Downloads")
VALID_SERVICES = {"amazon", "qobuz", "grilledcheese"}


def read_settings():
    defaults = {"lastPlaylistUrl": DEFAULT_PLAYLIST,
                "musicDir": "", "service": "amazon", "jobs": 3}
    if SETTINGS.is_file():
        try:
            data = json.loads(SETTINGS.read_text(encoding="utf-8-sig"))
            if isinstance(data, dict):
                defaults.update({key: data[key] for key in defaults if key in data})
        except (OSError, ValueError) as exc:
            print(f"Warning: unable to read settings.json ({exc}); using defaults.")
    return defaults


def save_settings(settings):
    # Keep keys compatible with Windows v1.4 so playlist URL and user choices
    # can be copied between computers without copying browser sessions.
    temp = SETTINGS.with_suffix(".json.tmp")
    temp.write_text(json.dumps(settings, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    temp.replace(SETTINGS)


def music_dir(settings):
    raw = str(settings.get("musicDir") or DEFAULT_MUSIC)
    return Path(os.path.expandvars(raw)).expanduser().resolve()


def service(settings):
    value = str(settings.get("service") or "amazon").lower()
    return value if value in VALID_SERVICES else "amazon"


def jobs(settings):
    try:
        count = int(settings.get("jobs", 3))
    except (ValueError, TypeError):
        count = 3
    return count if 1 <= count <= 20 else 3


def execute(*args):
    command = [str(CLI), *[str(a) for a in args]]
    print("\n> lucidadl", " ".join(repr(str(a)) if " " in str(a) else str(a) for a in args), flush=True)
    try:
        return subprocess.run(command, cwd=ROOT, check=False).returncode
    except FileNotFoundError:
        print("lucidadl is missing. Run INSTALL_ONCE.command.")
        return 127
    except KeyboardInterrupt:
        print("\nInterrupted by user.")
        return 130


def sync_music(settings):
    target = music_dir(settings)
    try:
        target.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        print(f"Could not create download folder: {exc}")
        return 2
    return execute("config", "--music", str(target))


def prompt(message, default=""):
    try:
        line = input(message)
        return line.strip() or default
    except (EOFError, KeyboardInterrupt):
        print()
        return None


def playlist_url(settings):
    previous = str(settings.get("lastPlaylistUrl") or DEFAULT_PLAYLIST)
    print(f"Saved playlist: {previous}")
    value = prompt("Paste a public playlist URL, or press Return to reuse: ", previous)
    if value is None:
        return None
    parsed = urlparse(value)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        print("Invalid URL. Paste the complete public playlist URL.")
        return None
    settings["lastPlaylistUrl"] = value
    save_settings(settings)
    return value


def confirm(message):
    answer = prompt(f"{message} [y/N]: ", "n")
    return bool(answer and answer.lower() in ("y", "yes"))


def get_file(default):
    value = prompt(f"Path to UTF-8 .txt file [Return: {default}]: ", str(default))
    if value is None:
        return None
    path = Path(value.strip('"\'')).expanduser()
    if not path.is_absolute():
        path = ROOT / path
    path = path.resolve()
    if not path.is_file():
        print(f"File not found: {path}")
        return None
    if path.suffix.lower() != ".txt":
        print("Please use a .txt file with one song or source URL per line.")
        return None
    try:
        enabled = [s.strip() for s in path.read_text(encoding="utf-8-sig").splitlines()
                   if s.strip() and not s.lstrip().startswith("#")]
    except (OSError, UnicodeError) as exc:
        print(f"Could not read UTF-8 input file: {exc}")
        return None
    if not enabled:
        print("This file contains no active entries.")
        return None
    print(f"Found {len(enabled)} active entries in {path.name}.")
    return path


def settings_menu(settings):
    print(f"\nProvider: {service(settings)} (current upstream availability may vary)")
    s = prompt("New provider (amazon/qobuz/grilledcheese), Return to keep: ")
    if s is None:
        return
    if s:
        if s not in VALID_SERVICES:
            print("Invalid provider; no change.")
        else:
            settings["service"] = s
    n = prompt(f"Concurrent jobs (1-20), Return to keep {jobs(settings)}: ")
    if n is None:
        return
    if n:
        if n.isdecimal() and 1 <= int(n) <= 20:
            settings["jobs"] = int(n)
        else:
            print("Invalid number; no change.")
    save_settings(settings)


def menu():
    if not CLI.is_file():
        print("Lucida is not installed. Run INSTALL_ONCE.command first.")
        return 2
    settings = read_settings()
    if sync_music(settings) != 0:
        print("Warning: download directory sync failed. Check path/permissions.")
    while True:
        target = music_dir(settings)
        print("\n" + "=" * 60)
        print(" LUCIDA macOS - Reusable Playlist Launcher")
        print("=" * 60)
        print(f"Music folder: {target}")
        print(f"Provider: {service(settings)}  |  Jobs: {jobs(settings)}")
        print(f"Saved playlist: {settings.get('lastPlaylistUrl')}")
        print("\n 1 - Preview playlist (no downloads)")
        print(" 2 - Check playlist matches (no downloads)")
        print(" 3 - Process playlist (authorized recordings only)")
        print(" 4 - Process tracks from a .txt file")
        print(" 5 - Process one track (artist/title or source URL)")
        print(" 6 - Retry interrupted/failed items")
        print(" 7 - Diagnostics / connectivity check")
        print(" 8 - Repair browser access / Chromium")
        print(" 9 - Change music output folder")
        print("10 - Open music folder in Finder")
        print("11 - Check edited playlist .txt (no downloads)")
        print("12 - Process edited playlist .txt")
        print("13 - Open Open Air review files")
        print(" S - Change provider / number of jobs")
        print(" U - Update lucidadl and Chromium")
        print(" 0 - Exit")
        choice = prompt("\nChoose an option: ")
        if choice is None or choice == "0":
            return 0
        choice = choice.lower()
        provider = service(settings)
        out_args = ("--out", str(target))
        concurrency = ("--jobs", str(jobs(settings)))
        if choice in {"1", "2", "3"}:
            url = playlist_url(settings)
            if url is None:
                continue
            if choice == "1":
                execute("playlist", url, "--dry-run")
            elif choice == "2":
                execute("playlist", url, "--check", "--service", provider, *concurrency)
            elif confirm("Process the playlist after reviewing matched versions and rights?"):
                execute("playlist", url, "--service", provider, *concurrency, *out_args)
        elif choice == "4":
            file = get_file(ROOT / "inputs" / "tracks.txt")
            if file and confirm("Process this text list for authorized recordings?"):
                execute("tracks", "--file", str(file), "--service", provider, *concurrency, *out_args)
        elif choice == "5":
            query = prompt("Enter Artist - Track, or a direct Qobuz/Amazon URL: ")
            if query and confirm("Process this authorized recording?"):
                execute("track", query, "--service", provider, *out_args)
        elif choice == "6":
            execute("retry")
        elif choice == "7":
            execute("doctor")
            if confirm("Run live Chromium and Lucida connectivity check?"):
                execute("doctor", "--live")
        elif choice == "8":
            print("Installing Playwright Chromium if required...")
            subprocess.run([sys.executable, "-m", "playwright", "install", "chromium"], check=False)
            execute("setup")
        elif choice == "9":
            raw = prompt("New absolute output folder (e.g. ~/Music/Lucida Downloads): ")
            if raw:
                proposed = Path(raw).expanduser()
                if proposed.is_absolute():
                    old = settings.get("musicDir", "")
                    settings["musicDir"] = str(proposed)
                    if sync_music(settings) == 0:
                        save_settings(settings)
                    else:
                        settings["musicDir"] = old
                        print("Previous directory retained.")
                else:
                    print("Please enter an absolute path (or a path beginning with ~/).")
        elif choice == "10":
            subprocess.run(["open", str(target)], check=False)
        elif choice in {"11", "12"}:
            file = get_file(EXAMPLES / "Open_Air_28_ready_for_recheck.txt")
            if file:
                name = prompt("Playlist name [Open Air - Reviewed]: ", "Open Air - Reviewed")
                if name is None:
                    continue
                if choice == "11":
                    execute("playlist-file", str(file), "--name", name,
                            "--check", "--service", provider, *concurrency)
                elif confirm("Process this reviewed playlist (authorized recordings only)?"):
                    execute("playlist-file", str(file), "--name", name,
                            "--service", provider, *concurrency, *out_args)
        elif choice == "13":
            subprocess.run(["open", str(EXAMPLES)], check=False)
        elif choice == "s":
            settings_menu(settings)
        elif choice == "u":
            subprocess.run(["bash", str(ROOT / "scripts" / "update.sh")], check=False)
        else:
            print("Unknown selection.")
        prompt("\nPress Return to return to the menu...")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sync-only", action="store_true", help="Set the saved music output folder")
    args = ap.parse_args()
    if args.sync_only:
        if not CLI.is_file():
            print("lucidadl not installed")
            return 2
        return sync_music(read_settings())
    return menu()

if __name__ == "__main__":
    try:
        sys.exit(main())
    except (KeyboardInterrupt, EOFError):
        print("\nExited.")
        sys.exit(0)
