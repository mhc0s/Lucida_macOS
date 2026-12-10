# Lucida macOS

**Version 1.1**  
A reusable macOS launcher for the third-party `lucidadl` command-line application, with a built-in audio metadata editor.

This package provides a menu-driven way to inspect public playlists, check track matches, process supported audio sources, and manage retrieved recordings. Version 1.1 adds **TagEditor**, a local tool for correcting audio metadata without re-encoding the audio.

> **Scope:** This repository contains local launcher scripts and configuration. The upstream `lucidadl` application, Python packages, and Playwright Chromium are installed separately during setup. Supported sources, matching results, available formats, and service connectivity depend on the upstream application. Use the software only for audio you are entitled to obtain or modify, in accordance with applicable law and service terms.

## Requirements

- macOS on Apple Silicon or Intel.
- Python 3.10 or newer. **Python 3.12 is recommended.**
- Internet access for initial installation, Chromium setup, and online matching operations.
- Terminal access. No administrative privileges should normally be required when a supported Python installation is already available.

If Python is not installed, use the official [Python for macOS installer](https://www.python.org/downloads/macos/) or, if Homebrew is already installed:

```bash
brew install python@3.12
```

## Package structure

The following reflects the **v1.1 filenames** and the reorganized directory shown in the macOS project:

```text
Lucida_macOS/
├── .venv/                  # Local Python environment (created during installation)
├── Documentation/
│   └── Version.txt         # Package version: 1.1
├── scripts/                # Core launcher, setup and metadata editor scripts
├── Installation.command    # One-time installation / environment repair
├── LucidaMacOS.command     # Main interactive downloader launcher
├── TagEditor.command       # Interactive audio metadata editor (new in v1.1)
├── UpdateLucida.command    # Update the upstream lucidadl application
├── Repair_Browser.command  # Reinstall Chromium and rerun browser setup
├── SystemCheck.command     # Environment diagnostics
├── settings.json           # Persistent launcher preferences
└── README.md               # This file
```

**Do not delete** `.venv/`, `scripts/`, or `settings.json` while using this installation. `.venv/` is specific to the current Mac and should not be copied from Windows or another operating system.

## Installation

Place the extracted `Lucida_macOS` directory in a permanent location. In Terminal, navigate to that directory and launch the installer:

```bash
cd "/path/to/Lucida_macOS"
bash ./SystemCheck.command
bash ./Installation.command
```

Replace `/path/to/Lucida_macOS` with the actual folder path. You can drag the folder from Finder into Terminal to insert its path.

The installer creates a local `.venv`, installs or updates `lucidadl`, installs Playwright's Chromium browser, synchronizes the music output directory, and runs the initial browser-access setup. The setup may open a Chromium window.

The `.command` files can also be opened from Finder. If double-click execution is blocked because the executable bit is missing, run the file using `bash` as shown above. Do not disable macOS security settings to run the package.

## Start Lucida

From Terminal:

```bash
cd "/path/to/Lucida_macOS"
bash ./LucidaMacOS.command
```

The interactive menu includes the following operations:

| Menu | Action |
| --- | --- |
| `1` | Preview a public playlist without downloading |
| `2` | Check playlist matches without downloading |
| `3` | Process a reviewed playlist |
| `4` | Process tracks or source URLs from a UTF-8 `.txt` file |
| `5` | Process one track by artist/title or direct supported track URL |
| `6` | Retry interrupted or failed items |
| `7` | Run diagnostics and optional live connectivity check |
| `8` | Repair Chromium and browser-access setup |
| `9` | Change the music output directory |
| `10` | Open the music directory in Finder |
| `11` | Check a manually edited playlist text file |
| `12` | Process a manually edited playlist text file |
| `13` | Open the historical *Open Air* review folder, if present |
| `S` | Change the provider or concurrent job count |
| `U` | Update `lucidadl` and Chromium |
| `0` | Exit |

### Playlist workflow

For a Spotify playlist, use option `1` to inspect its track list, then option `2` to review automatic matches. Check artist names, versions, remixes, and albums before selecting option `3` for recordings you are permitted to retrieve. An unresolved match does **not** necessarily mean the recording is unavailable.

For a single direct Amazon Music track link, use option `5` and paste the track URL when prompted. For multiple tracks, create a UTF-8 `.txt` file with one artist/title query or supported source URL per line, then use option `4`.

The default download folder is:

```text
~/Music/Lucida Downloads
```

Change it through menu option `9`, or edit `musicDir` in `settings.json` and relaunch the program.

## Audio metadata editor (v1.1)

Version 1.1 includes **TagEditor** for editing one local audio file at a time. It supports `.flac`, `.mp3`, `.m4a`, and `.mp4` audio files using the Python `mutagen` library. FLAC uses Vorbis comments, MP3 uses ID3, and M4A/MP4 uses MP4 metadata atoms.

Run the interactive editor:

```bash
cd "/path/to/Lucida_macOS"
bash ./TagEditor.command
```

Drag an audio file from Finder into the Terminal window, then press Return. The editor displays its current metadata and prompts for replacement values. **Leave a field blank to keep its current value.** Available fields are title, artist, album, album artist, track number, release date/year, and genre.

The editor previews changes and asks for confirmation before saving. Optional features include renaming the filename to match the title and creating a `.bak` copy of the original file. It does **not** re-encode the audio, and it normally preserves other metadata and embedded artwork.

### Direct tag-editing commands

Preview a title change without modifying the file:

```bash
./.venv/bin/python scripts/edit_audio_tags.py \
  "/path/to/song.flac" \
  --title "Correct Track Title" --dry-run
```

Update a title and artist, create a backup, and rename the file:

```bash
./.venv/bin/python scripts/edit_audio_tags.py \
  "/path/to/song.flac" \
  --title "Correct Track Title" \
  --artist "Correct Artist" \
  --backup --rename
```

View metadata only:

```bash
./.venv/bin/python scripts/edit_audio_tags.py "/path/to/song.flac" --show
```

Other supported options include `--album`, `--album-artist`, `--track` (such as `3/12`), `--date`, and `--genre`. The editor requires `mutagen`; the interactive launcher installs it into `.venv` if missing.

> **Backup advice:** Use `--dry-run` for uncertain edits and `--backup` for valuable recordings. The editor does not overwrite an existing filename when renaming. If a `.bak` file already exists, its backup operation stops rather than replacing it.

## Configuration

`settings.json` contains the **custom launcher's** saved preferences, rather than the downloader's browser credentials. Typical contents are:

```json
{
  "lastPlaylistUrl": "https://open.spotify.com/playlist/37i9dQZF1DWSYVW0BVc4a3",
  "musicDir": "",
  "service": "amazon",
  "jobs": 3
}
```

| Key | Meaning |
| --- | --- |
| `lastPlaylistUrl` | Most recently entered playlist URL |
| `musicDir` | Absolute music output path; empty string uses the default folder |
| `service` | Preferred source provider, initially `amazon` |
| `jobs` | Concurrent tasks, initially `3` (launcher accepts 1–20) |

Keep valid JSON syntax when editing this file. Changes take effect when the launcher is restarted. The upstream application maintains some of its own state separately.

## Maintenance and troubleshooting

Run maintenance commands from the project directory:

```bash
bash ./SystemCheck.command
bash ./Repair_Browser.command
bash ./UpdateLucida.command
```

- **Python or `.venv` missing:** Run `bash ./Installation.command` after confirming a compatible Python installation.
- **Playwright Chromium executable missing:** Run `bash ./Repair_Browser.command` or `./.venv/bin/python -m playwright install chromium`.
- **Playlist partly matched:** Review unmatched titles and recording versions. Match checking may return a nonzero status when some entries remain unresolved.
- **Tag editor reports missing `mutagen`:** Run `bash ./TagEditor.command` once to install its dependency, or use `./.venv/bin/python -m pip install mutagen`.
- **`.command` file does not open from Finder:** Launch it with `bash ./Filename.command` in Terminal.
- **Old filenames in diagnostic messages:** Some underlying scripts may still mention their original v1.0 names (`INSTALL_ONCE.command`, `START_LUCIDA.command`, and similar). With the renamed v1.1 layout, use the corresponding launchers listed in this README.

Updating `lucidadl` through `UpdateLucida.command` updates the **upstream Python application**, not the version number of this custom wrapper. Keep `Documentation/Version.txt` consistent with the wrapper release.

Browser-access profiles and recovery state may contain account or session information. Do not upload those directories, credentials, or local environment files to a public repository. Avoid committing `.venv/`, downloaded audio, browser profiles, or backups.

## Version history

### v1.1 — Audio tag editing and reorganized launchers

- Added `TagEditor.command` and `scripts/edit_audio_tags.py` for interactive and command-line audio metadata editing.
- Added optional metadata previews, `.bak` backups, and filename renaming.
- Renamed the user-facing macOS `.command` launchers and organized version information under `Documentation/`.

### v1.0 — Initial macOS release

- Added a reusable playlist menu, persisted settings, a local Python virtual environment, Playwright browser setup, diagnostics, and update/repair utilities.

## Credits and upstream dependency

This package is a local convenience wrapper around the third-party [`lucidadl`](https://github.com/Jude-A/lucidadl) project. Metadata editing uses [`mutagen`](https://mutagen.readthedocs.io/). Neither dependency is bundled with this README.
