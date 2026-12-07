# Oscil Studio

A single-file, browser-based audio-reactive 3D & WebGL visual studio for music reels and live visuals — featuring 6 built-in procedural 3D/shader stages, `.glb`/`.gltf` model import, video/photo FX post-processing, 18+ timed lyric styles, 4 HUD themes, and offline 60s WebM export.

**Live Demo (GitHub Pages):** `https://<your-username>.github.io/oscil-studio/`

## Features
- **WebGL & 3D Stages**: 6 procedural scenes (*The Ashen Canopy*, *Hollow Monoliths*, *Prism Crystal*, *Aurora Veil*, *Event Horizon*, *The Infinite Spans*) plus `.glb`/`.gltf` import, **Auto-Vibe Camera**, and **Cam Dots** beat-synced camera keyframes.
- **18+ Lyric Styles & Scrubber**: Typography presets, WebGL Print Looks (*Xerox Print*, *Toner Red*, *Bone Strip*, *Night Scan*, *Film Burn*, *Halftone Poster*, *Smoke Ghost*), and 6 procedural 2D FX styles (*Thermal Burn*, *Thorn Etch*, *Shatter Cut*, *CRT Phosphor*, *Melted Wax*, *Kinetic Ghost*) with a **Style Scrubber**, **Style Intensity** (`0%–150%`), no-repeat **Text Auto-Vibe**, and custom `.TTF`/`.OTF` font upload.
- **4 HUD Themes**: Switch anytime between **Green** (*Brutalist Forest*), **Purple** (*Minimal Wave*), **Gold** (*Analog Bronze*), and **Red** (*Industrial Oxide*).
- **Offline Video Export**: Record directly in-browser to `.webm` (VP9/VP8 + Opus audio, up to `60s`) with `Save / Load .json` project portability.

## Quick Start Guide
1. **Load Audio / Visuals**: Drop or upload an audio track (and optional video/photo or `.glb`/`.gltf` model), or pick any built-in 3D stage in the **3D Stage** workspace.
2. **Add & Sync Lyrics**: Switch to **Text & Lyrics**, paste lyrics or import `.TXT`/`.LRC`/`.SRT`, then click **Load & Slice**, **Beat-Slice**, **Tap-Sync [T]**, or **AI Sync Lyrics** (with the optional local helper running).
3. **Choose Aspect Ratio & Style**: Pick `9:16`, `1:1`, `16:9`, `4:3`, or `5:4` in the top bar; use **Style Preset**, the **Style Scrubber** (`◀` / slider / `▶`), **Style Intensity**, or **✦ Text Auto-Vibe** + **Apply Style to All**.
4. **Export Video**: Set resolution/FPS (`720p`/`1080p`, `30`/`60fps`) in the top-right export menu and click **Export WebM**.

## Keyboard Shortcuts
| Shortcut | Action |
| :--- | :--- |
| `Space` | Play / Pause timeline |
| `←` / `→` | Seek `-1s` / `+1s` (`Shift` for `±0.1s`) |
| `Home` | Stop and jump to start |
| `T` | Tap-sync next lyric clip |
| `C` | Add Cam Dot at playhead |
| `X` | Activate `+ Text` placement tool |
| `B` | Trigger Demo Beat pulse |
| `G` | Toggle 3D/stage grid overlay |
| `Delete` / `Backspace` | Delete selected lyric clip |
| `Ctrl+Z` / `Cmd+Z` | Undo last deleted clip |
| `Esc` | Exit `+ Text` tool or deselect clip |

## Optional Local AI Lyric Sync Helper
For automatic vocal isolation + word/line alignment (Demucs + Whisper `stable-ts`), run the local Windows helper on `http://127.0.0.1:8787`:
1. Install **Python 3.10+** with **Add Python to PATH** enabled.
2. Click **↓ Helper** in the **Text & Lyrics** panel (or use `start_lyric_sync.bat` and `lyric_sync_server.py` from this repo).
3. Double-click `start_lyric_sync.bat` (first launch creates `.venv` and installs dependencies) and keep the terminal window open while using **AI Sync Lyrics**.

## How to Run
- **Direct Open**: Open `index.html` in **Google Chrome** or **Microsoft Edge**.
- **Static Server (recommended)**: Serve the folder with any static HTTP server (e.g. `npx serve .` or `python -m http.server 8000`) and open `http://localhost:8000/index.html`.

## Privacy & Limitations
- Everything runs locally in your browser; no audio, video, images, 3D models, or projects are uploaded to any server (Three.js `r187` and Google Fonts load from public CDNs).
- If Three.js CDN is unreachable, *The Ashen Canopy* and `.glb`/`.gltf` import automatically fall back to WebGL shader scenes (*Hollow Monoliths*).
- Browser `MediaRecorder` export is capped at **60 seconds** per recording (Chrome or Edge recommended).
