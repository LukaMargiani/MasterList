<p align="center"><img src="assets/logo.png" width="140" alt="MasterList logo"></p>

<h1 align="center">MasterList</h1>

A free, open-source Windows app for musicians and mastering engineers that keeps track of **every premaster and
master you bounce**. You make a list of tracks once (an album, an EP, a client job). From then on MasterList notices
each new bounce in the folders you work in, logs it as the next version of the right track, analyzes it, and keeps a
copy in your library.

You always know which export is the newest, how it measures against the last one, which version is on SoundCloud or
Exibeat, and which tracks are still open.

![Main window](docs/shot-main.png)

> MasterList is an independent project. It is not made, endorsed or supported by SoundCloud, Exibeat, Plugin Alliance
> or Ableton. Those names are used only to describe what the app works alongside.

---

## Contents

- [What it does](#what-it-does)
- [Install](#install)
- [Quick start](#quick-start)
- [Lists and tracks](#lists-and-tracks)
- [How bounces are matched to tracks](#how-bounces-are-matched-to-tracks)
- [Versions](#versions)
- [Watch folders and the library](#watch-folders-and-the-library)
- [Upload tracking](#upload-tracking)
- [The analysis panel](#the-analysis-panel)
- [A/B player](#ab-player)
- [Client reports](#client-reports)
- [Tray, notifications and backups](#tray-notifications-and-backups)
- [Settings menu](#settings-menu)
- [Keyboard and mouse](#keyboard-and-mouse)
- [Where your data lives](#where-your-data-lives)
- [Troubleshooting](#troubleshooting)
- [Building from source](#building-from-source)
- [How this was made](#how-this-was-made)
- [License](#license)

---

## What it does

- **Lists of tracks** for each album, EP, single batch or client, with a due date, a client status, notes and an
  optional task per track.
- **Automatic version logging.** Bounce `Tanto_m3.wav` to your Desktop and it shows up as the next master of
  *Tanto*, with no typing. Premasters and masters are told apart by the file name.
- **Forgiving name matching.** `Tanto_m3`, `Tanto (KLM)`, `Tantō_mx2ms2` and `TANTO_xmtp` all count as *Tanto*.
  Accents, capitals, spaces and apostrophes don't matter (`Bocetas` = `Boceta's`).
- **One file is one version**, wherever it sits. The same bounce on the Desktop, on an external SSD and in the library
  is counted once.
- **Newest premaster and newest master, always visible.** Every other version shows how much older it is than the
  newest of its kind.
- **A library folder** that collects a neatly named copy of every bounce, sorted by list and track. Your original
  files are never moved, renamed or changed.
- **Upload tracking** for SoundCloud and Exibeat: one click marks which version is online, and a *Needs reupload* view
  lists every track with a newer version than the one you uploaded.
- **Analysis of every bounce**, in the style of a mastering QC tool:
  - integrated, momentary and short-term loudness;
  - true peak, PLR and loudness range;
  - clipped samples, correlation, stereo width and low-end mono-compatibility;
  - a loudness-over-time graph;
  - a frequency response with Mid, Side and Stereo views, a 4.5 dB/octave tilt and 1/3-octave smoothing;
  - a comparison with any other version of the same track.
- **A/B player** with loudness matching, to hear two versions back to back.
- **Client reports**: a printable one-page summary of a version and how it changed.
- **Runs in the tray**, starts with Windows if you want, and sends a Windows notification when a new bounce arrives.
- **You decide when a track is done.** Tick it off after the first master or the seventh. Nothing is ticked off
  automatically.

---

## Install

1. Download `MasterList.exe` from [Releases](../../releases), or [build it yourself](#building-from-source).
2. Put it in a folder of its own, for example `Documents\MasterList\`. It saves your lists in a file next to itself.
3. Double-click it. Windows SmartScreen may warn you because the app isn't signed: click **More info → Run anyway**.

Requirements: Windows 10 or 11 with the Microsoft Edge WebView2 runtime, which Windows 11 already includes.

---

## Quick start

1. Click **+ Watch a folder** and pick the folder you bounce into, such as your Desktop. Add more folders if you
   export to several places, such as an external SSD.
2. Optionally, click **+ Library folder** and pick a library folder. MasterList keeps a copy of every bounce there.
3. Type a list name on the left (for example *Aurora EP*) and press Enter.
4. Add your tracks by name, as they appear in your bounce file names. Files that are already in your folders are
   matched straight away.
5. Keep working. Each new bounce appears under its track within a few seconds.

The first time you open MasterList, a short guided tour shows you around. You can run it again any time from the
**⚙ settings** button (top right) → **Tutorial**, or turn on **Help mode** and hover over anything to see what it does.

---

## Lists and tracks

- **Lists** sit on the left. The number next to each list is how many of its tracks are still open. A list can have
  a client name, which appears on client reports.
- **Tracks:** click anywhere on a track's row to open or close it. The row shows:
  - the latest version and when it was bounced;
  - the task, the client status and the due date (red when overdue);
  - which version is on SoundCloud and Exibeat. ⚠ means a newer version exists.
- **Tick the checkbox** to cross a track off. **Revision requested (reopen)** opens it again.
- **Additional details** (inside an open track) holds the due date, client status, notes and task. It stays closed
  until you need it, and its heading shows what's filled in.
- **Right-click a track** for *Rename track*, *Remove older versions* and *Delete track*. **Right-click a version**
  for *Remove version from app*. Every delete or remove asks you first and says exactly what will happen.
- **Sorting:** above the track list you can sort by due date, newest added, oldest added, A–Z or Z–A. *Crossed-out
  tracks to the bottom* moves finished tracks down. Untick it to keep them where they are.
- The list title and the add-track bar stay at the top while you scroll, so you can add a track from anywhere.

---

## How bounces are matched to tracks

A file is matched to a track when the track's name appears in the file name. Before comparing, both names are
simplified:

- capitals are ignored;
- accents are removed (`ō` → `o`, `é` → `e`);
- spaces, underscores, dashes, brackets and apostrophes (including `’` and `ʼ`) are ignored.

So `Kammerde - Tantō_mx2ms2.wav` matches *Tanto*, and `bocetaʼs (KLM).wav` matches *Boceta's*. If several tracks
match, the longest name wins, so *Tanto Remix* doesn't steal files from *Tanto*.
A track can be in several lists (say *All tracks* and an EP): each list gets the file, and the library keeps one copy.

**Premaster or master:** if the file name contains "premaster" in any spelling (`Pre-Master`, `pre_mstr`, `PREMSTR`,
…) it's a premaster. Everything else is a master.

**Supported files:** WAV, AIFF, FLAC, MP3, M4A and OGG.

**Fresh bounces:** a file that was modified in the last minute is only logged once its size and date stop changing,
so half-written exports are never logged.

---

## Versions

- Each track counts its premasters and masters separately: *premaster v1*, *master v1*, *master v2*, …
- **Newest premaster / newest master:** the newest of each kind gets a badge. Every other version says how much older
  it is than the newest of its kind, for example "2 days older than master v3". The A/B player marks the newer side too.
- **Tags:** add your own tags to any version (*client approved*, *radio edit*, *sent to label*). Tags you used before
  are suggested.
- **Remove version from app** hides a version without touching the file, and scans won't add it back. Removed
  versions are listed under *Removed versions*, where you can restore them.
- **Remove older versions** keeps only the latest premaster and the latest master.

### One file, one version

A bounce is the same version wherever it is found: in two watched folders, through a folder shortcut, or as
MasterList's own renamed copy in the library. Two files are the same bounce when:

- they have the same name and the same modified time, **or**
- they have **the same size in bytes and modified times within 2 seconds** of each other.

The 2-second window exists because external drives formatted as exFAT or FAT32 round file times when you copy to
them. When a bounce is found in several places, MasterList shows the original location rather than the library copy.

---

## Watch folders and the library

- **Watch folders** are scanned every 5 seconds, including all their subfolders, however deep. A drive root (such as `E:\`), the
  Desktop and your user folder are searched only 4 levels deep, so a broad folder stays quick to scan. Folders named *Samples*,
  *Backup*, *Ableton Project Info*, hidden folders and system folders are skipped. **↻ Refresh** scans right away.
- **Moving a bounce** between watched folders (Desktop → SSD) keeps it the same version and updates where it lives.
- If a file disappears from every watched folder, its version is marked "not in any watched folder now" and keeps
  its history and analysis.
- **The library:** when set, each new bounce is copied to `Library\<List>\<Track>\<Track> - <master|premaster>
  <date>.wav`. The copy keeps the original's modified date, and existing files are never overwritten. The library is
  scanned too, so files you put there yourself are matched as well.
- **Several libraries:** add as many library folders as you like. All of them are scanned; new copies go to the
  starred one (★). Click ☆ on another library to send copies there instead.
- **Folder dropdown:** with more than three folders, the folder pills fold into one **Folders** button. Click it to
  show or hide them; clicking anywhere else closes it.

---

## Upload tracking

Each **master** has a **SoundCloud** and an **Exibeat** button. Premasters don't: nobody uploads a premaster, so they
never count towards uploads or *Needs reupload*.

- Click it when you upload that version. It turns green, and the version that was green before turns gray.
- Hover over it to see when it was uploaded. Click a green button again to undo.
- The track row shows which master is on each platform, on its own line under the track name, with ⚠ when a newer
  master exists.
- **⚠ Needs reupload** on the left lists every track, across all lists, whose newest master is newer than the one
  you uploaded.

MasterList doesn't upload anything itself. It records what you did.

---

## The analysis panel

![Analysis panel with charts](docs/shot-charts.png)

Click a track or a version to see its analysis on the right. Every bounce is analyzed in the background, newest
first. Drag the divider to make the panel wider or narrower, or double-click it to reset.

| Readout | What it tells you |
|---|---|
| Integrated loudness | LUFS over the whole track, with momentary and short-term maximum |
| True peak | dBTP. Above −1 dBTP the track may distort when encoded to MP3 or AAC |
| PLR | Peak-to-loudness ratio, a quick measure of how much the track was limited |
| Loudness range | Macro dynamics (EBU LRA) |
| Clipped samples | Samples at 0 dBFS |
| Correlation | Overall stereo correlation, plus the lowest 3-second stretch |
| Stereo width | From 0 (mono) to 50 (very wide); above 50 means out-of-phase content |
| Low end < 150 Hz | Bass correlation, where 1 means mono |

Every readout also shows the difference from the previous version of the same kind.

**Loudness over time** draws the short-term loudness across the track, with the previous version as a second line.

**Frequency response** works like the spectrum view in mastering QC tools:

- **Mid**, **Side** and **Stereo** views;
- a 4.5 dB/octave tilt, so a balanced mix reads roughly flat;
- 1/3-octave smoothing;
- EQ-style grid lines at 20, 50, 100, 200, 500 Hz, 1, 2, 5, 10 and 20 kHz, with the SUB, BASS, MIDS, PRESENCE and AIR
  bands marked;
- a dashed line for any other version you pick, and a note on the biggest change between them (for example
  "+3.0 dB around 57 Hz").

**Analyze again** re-measures a version, for example after you replaced the file.

---

## A/B player

Click **▶ A/B compare** to open the player at the bottom of the window. It starts with the selected version as A and
the previous version of the same kind as B. You can pick any two versions.

- **Space** plays and pauses. **X** switches between A and B at the same position.
- **Match loudness** turns the louder version down to the quieter one, so you compare the sound and not the level.

---

## Client reports

**Client report** makes a one-page HTML report of the selected version:

- the loudness and stereo readouts, with changes since the previous version;
- the graphs;
- an optional message you type.

It opens in your browser, ready to print or save as PDF.

---

## Tray, notifications and backups

- **Closing the window** keeps MasterList running in the system tray, so it keeps watching your folders. To really
  quit, right-click the tray icon and choose **Quit MasterList**.
- **Start with Windows** is in the tray menu.
- **Notifications:** while the window is hidden, a new bounce shows a Windows notification. While it's open, a
  message appears in the app.
- **Only one copy runs.** Starting MasterList again brings the open window to the front.
- **Export backup** saves all your lists as a JSON file. **Import backup** replaces everything with a backup, after
  asking you. Both are in the **⚙ settings** menu.

---

## Settings menu

The **⚙** button at the top right holds:

- **How matching works:** a short explanation of how bounce names are matched to tracks.
- **Help mode:** while it's on, hover over any part of the app to see what it does. In the analysis panel every
  metric, chart and control has its own explanation, with typical values to aim for (for example streaming
  loudness targets, safe true peak, how much PLR means heavily limited, mono-compatible bass). Turn it off from the
  menu, the × next to *Help mode*, or Escape.
- **Tutorial:** a guided tour that points at each part of the app in the order you'd use it: create a list, watch
  folders, add tracks, open a track, mark uploads, read the analysis. It starts by itself only the very first time
  MasterList opens on a new install, never again after that.
- **Export backup** and **Import backup**.

---

## Keyboard and mouse

| Action | How |
|---|---|
| Open or close a track | Click anywhere on its row |
| Rename, remove or delete | Right-click a track or version. Arrow keys move through the menu, Escape closes it |
| Show a version's analysis | Click the version |
| Resize the analysis panel | Drag the divider, or focus it and use the arrow keys. Double-click resets |
| Play / pause in the A/B player | Space |
| Switch A and B | X |
| Cancel a confirmation | Escape, or click outside it |

---

## Where your data lives

- Your lists are saved in `masterlist-data.json`, **next to `MasterList.exe`**. Move both together.
- Audio files are only ever **read**. MasterList never moves, renames, changes or deletes a file you made. The only
  files it writes are its own data file, library copies, and reports you choose to save.
- Nothing is sent anywhere. MasterList works fully offline.

---

## Troubleshooting

**A bounce isn't showing up.**

- Check that its folder, or any folder above it, is watched (within 4 levels if that is a drive root, the Desktop or
  your user folder).
- Check that the file name contains the track name.
- Click **↻ Refresh**.
- A file being written right now is logged once it stops changing.

**A bounce went to the wrong track.** The longest matching track name wins. Rename one of the tracks (right-click
→ *Rename track*) so the names are more distinct.

**The same file shows up twice.** That was possible in older versions when a copy sat on an exFAT or FAT32 drive.
Version 1 merges these duplicates automatically the first time it starts.

**The app doesn't start.** Install the
[Microsoft Edge WebView2 runtime](https://developer.microsoft.com/microsoft-edge/webview2/).

---

## Building from source

You need Python 3.10 or newer on Windows.

Run it from source:

```bash
pip install -r requirements.txt
python MasterList.py
```

Build the one-file `.exe` next to the source:

```bash
build.bat
```

`build.bat` builds in its own clean virtual environment, so unrelated large libraries on your PC don't end up inside
the app. The result is about 60 MB.

### Code layout

| File | What it holds |
|---|---|
| `MasterList.py` | The window, tray and single-instance handling, folder scanning, library copies, audio analysis (loudness, true peak, stereo, frequency response) and the local server that streams audio to the player |
| `masterlist.html` | The whole interface: lists, matching rules, version logic, upload tracking, analysis panel, charts, A/B player, client reports and the skin |
| `build.bat` | Builds `MasterList.exe` with PyInstaller |
| `MasterList.ico`, `assets/logo.png` | The app icon and logo |
| `docs/` | Screenshots for this README |

The matching and same-file rules carry self-checks (`console.assert`) that run every time the interface loads.

---

## How this was made

MasterList was vibe-coded with [Claude](https://claude.com/claude-code). The idea, the design, testing on my own
sessions and every decision were mine; Claude wrote most of the code.

## License

MIT. See [LICENSE](LICENSE).

**Logo:** the MasterList logo (`assets/logo.png`, `MasterList.ico`) is © Luka Margiani, all rights reserved. It is
**not** covered by the MIT license. You may keep it in unmodified copies and builds of this app, but do not use it for
other projects or for a fork published under a different name.
