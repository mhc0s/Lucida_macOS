#!/usr/bin/env python3
"""Edit FLAC/Vorbis, MP3/ID3, and M4A/MP4 metadata without re-encoding audio."""
from __future__ import annotations

import argparse
import re
import shlex
import shutil
import sys
from pathlib import Path

try:
    from mutagen.flac import FLAC
    from mutagen.mp3 import MP3
    from mutagen.easyid3 import EasyID3
    from mutagen.mp4 import MP4
except ImportError:
    sys.exit("Missing dependency: mutagen. Run the kit's EDIT_AUDIO_TAGS.command once to install it.")

FIELDS = ("title", "artist", "album", "albumartist", "tracknumber", "date", "genre")
LABELS = {
    "title": "Title", "artist": "Artist", "album": "Album",
    "albumartist": "Album artist", "tracknumber": "Track number",
    "date": "Year/date", "genre": "Genre",
}
MP4_KEYS = {
    "title": "\xa9nam", "artist": "\xa9ART", "album": "\xa9alb",
    "albumartist": "aART", "tracknumber": "trkn",
    "date": "\xa9day", "genre": "\xa9gen",
}


def load_audio(path: Path):
    suffix = path.suffix.lower()
    if suffix == ".flac":
        audio = FLAC(str(path))
        if audio.tags is None:
            audio.add_tags()
        return audio, "vorbis"
    if suffix == ".mp3":
        audio = MP3(str(path), ID3=EasyID3)
        if audio.tags is None:
            audio.add_tags()
        return audio, "easyid3"
    if suffix in (".m4a", ".mp4"):
        audio = MP4(str(path))
        if audio.tags is None:
            audio.add_tags()
        return audio, "mp4"
    raise ValueError("Supported formats: .flac, .mp3, .m4a, .mp4")


def existing_tags(audio, kind):
    out = {}
    for field in FIELDS:
        key = MP4_KEYS[field] if kind == "mp4" else field
        values = audio.tags.get(key, [])
        if field == "tracknumber" and kind == "mp4":
            out[field] = ", ".join(
                str(v[0]) + ("/" + str(v[1]) if v[1] else "") for v in values
            )
        else:
            out[field] = "; ".join(map(str, values))
    return out


def normalize_updates(updates):
    for field, value in updates.items():
        if value is None:
            continue
        if not value.strip():
            raise ValueError(f"{LABELS[field]} must not be empty; omit it to preserve the original tag.")
        if field == "tracknumber" and not re.fullmatch(r"\d+(?:/\d+)?", value):
            raise ValueError("Track number must be like 5 or 5/12.")
    return {k: v.strip() for k, v in updates.items() if v is not None}


def safe_filename(name):
    # Colon is converted for cross-platform compatibility with common Windows music libraries.
    name = re.sub(r'[/:\\\x00-\x1f]', "_", name).strip().strip(".")
    if not name or name in {".", ".."}:
        raise ValueError("The title cannot be used as a filename.")
    return name


def apply(path, updates, *, dry_run=False, rename=False, backup=False, show_only=False):
    if not path.is_file():
        raise FileNotFoundError(path)
    updates = normalize_updates(updates)
    audio, kind = load_audio(path)
    before = existing_tags(audio, kind)

    print(f"File: {path}")
    print(f"Metadata: {'Vorbis comments' if kind == 'vorbis' else 'ID3' if kind == 'easyid3' else 'MP4 atoms'}")
    print("Current tags:")
    for field in FIELDS:
        print(f"  {LABELS[field]:<14}: {before[field] or '(unset)'}")

    if show_only or (not updates and not rename):
        return path

    if rename:
        chosen = updates.get("title") or before["title"]
        if not chosen:
            raise ValueError("Cannot rename: no title tag or --title supplied.")
        destination = path.with_name(safe_filename(chosen) + path.suffix)
        if destination != path and destination.exists():
            raise FileExistsError(f"Rename target already exists: {destination}")
    else:
        destination = path

    print("\nProposed changes:")
    for k, v in updates.items():
        print(f"  {LABELS[k]}: {before[k] or '(unset)'} -> {v}")
    if rename:
        print(f"  Filename: {path.name} -> {destination.name}")
    if dry_run:
        print("\nPreview only; no files changed.")
        return path

    if backup:
        backup_path = path.with_name(path.name + ".bak")
        if backup_path.exists():
            raise FileExistsError(f"Backup already exists: {backup_path}")
        shutil.copy2(path, backup_path)
        print(f"Backup: {backup_path}")

    for field, value in updates.items():
        key = MP4_KEYS[field] if kind == "mp4" else field
        if kind == "mp4" and field == "tracknumber":
            parts = value.split("/", 1)
            audio.tags[key] = [(int(parts[0]), int(parts[1]) if len(parts) > 1 else 0)]
        else:
            audio.tags[key] = [value]
    if updates:
        audio.save()
    if destination != path:
        path.rename(destination)
    print(f"\nSaved: {destination}")
    return destination


def parse_dropped_path(line: str) -> Path:
    # Supports Finder drag-and-drop terminal paths, escaped spaces, and quoted paths.
    pieces = shlex.split(line.strip())
    if len(pieces) != 1:
        raise ValueError("Enter or drag exactly one audio file path.")
    return Path(pieces[0]).expanduser()


def interactive():
    print("Mac audio tag editor | FLAC / MP3 / M4A")
    print("Drag one audio file from Finder into this Terminal window and press Return.")
    path = parse_dropped_path(input("Audio file: "))
    audio, kind = load_audio(path)
    before = existing_tags(audio, kind)
    print("\nCurrent metadata:")
    for field in FIELDS:
        print(f"  {LABELS[field]}: {before[field] or '(unset)'}")
    print("\nEnter new values. Press Return to keep an existing field.")
    updates = {}
    for field in FIELDS:
        text = input(f"{LABELS[field]} [{before[field]}]: ").strip()
        if text:
            updates[field] = text
    rename = input("Rename audio file to the updated title? [y/N]: ").strip().lower() in ("y", "yes")
    backup = input("Create a backup (.bak) first? [y/N]: ").strip().lower() in ("y", "yes")
    if not updates and not rename:
        print("No changes requested.")
        return
    print()
    apply(path, updates, dry_run=True, rename=rename)
    confirmation = input("Apply these changes? [y/N]: ").strip().lower()
    if confirmation in ("y", "yes"):
        apply(path, updates, rename=rename, backup=backup)
    else:
        print("Cancelled; no files changed.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", nargs="?", type=Path, help="Path to one audio file")
    parser.add_argument("--title", help="New track title")
    parser.add_argument("--artist", help="New artist")
    parser.add_argument("--album", help="New album")
    parser.add_argument("--album-artist", dest="albumartist", help="New album artist")
    parser.add_argument("--track", dest="tracknumber", help="Track number, e.g. 3 or 3/12")
    parser.add_argument("--date", help="Release year or date")
    parser.add_argument("--genre", help="Genre")
    parser.add_argument("--rename", action="store_true", help="Rename the filename to match the title")
    parser.add_argument("--dry-run", action="store_true", help="Preview without writing")
    parser.add_argument("--backup", action="store_true", help="Create file.bak before editing")
    parser.add_argument("--show", action="store_true", help="Show current tags only")
    parser.add_argument("--interactive", action="store_true", help="Prompt for path and metadata")
    args = parser.parse_args()
    try:
        if args.interactive or args.file is None:
            interactive()
            return
        updates = {field: getattr(args, field) for field in FIELDS}
        apply(args.file.expanduser(), updates, dry_run=args.dry_run,
              rename=args.rename, backup=args.backup, show_only=args.show)
    except (OSError, ValueError, Exception) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
