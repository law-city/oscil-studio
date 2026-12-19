# Oscil Studio v1.1

A single-file, browser-based audio-reactive 3D stage, WebGL FX compositor, and NLE video studio built for music visuals and reels. Layer procedural 3D worlds, 12 GPU post-FX modules, multi-track Adjustment Layers, rotatable clip speed curves, and kinetic lyrics—then export frame-accurate MP4, WebM, or WAV directly in your browser.

**Live App (GitHub Pages):** https://law-city.github.io/oscil-studio/

---

## Features

- **3D Stages & `.GLB` Import (`Stage` tab):** 7 built-in procedural 3D/shader worlds (*The Ashen Canopy*, *Hollow Monoliths*, *Prism Crystal*, *Aurora Veil*, *Event Horizon*, *The Infinite Spans*, and *Cymatic Beads* — a GPGPU audio-reactive 3D sphere-impostor simulation with **Plate Mandalas** and **Macro Swarm** modes, smart **Bead Density** up to `262K`, **Bead Finish**, optical **Macro Bokeh (DOF)**, and 8 curated palettes) plus `.GLB`/`.GLTF` model import with material overrides (`Original`, `Wireframe`, `PS1 Flat-Shaded`, `Liquid Chrome`), floor styles, weather/atmosphere presets, **Auto-vibe**, **Auto-sync beat drops**, and beat-synced **Camera Dots** (`C`) with per-dot **Hard Cut** (`◆`) / **Smooth** (`●`) transitions (`Alt+Click` to toggle).
- **Video FX, Saved Presets & GPU Adjustment Layers (`FX` tab):**
  - 12 modular WebGL FX cards (*Source & transform*, *Basic color & blur*, *Echo & light rays*, *Edge glow & halation*, *CRT & analog TV* with `Sony PVM Aperture` / `Phosphor RGB Grille` / `Arcade Shadow Mask`, *Patterns & frequencies*, *Distortion & warp*, *Blob tracking HUD*, *Lumetri color & stylize*, *Frames & layouts*, *Optics, crunch & shake*, *Liquid melt & freeze*).
  - **GPU-Composited Adjustment Layers (`ADJ 1–3`):** Multi-pass FBO compositing with 12 blend modes (`Normal`, `Screen`, `Add`, `Multiply`, `Overlay`, `Soft Light`, `Hard Light`, `Difference`, `Exclusion`, `Color Dodge`, `Lighten`, `Darken`), opacity, **Audio Op** beat-reactive opacity, and `Stacked` vs `Clean Input` routing.
  - **Saved Presets & Context-Aware Auto-vibe:** Pinned `Clean Raw` reset tile, `+ Save` live thumbnail snapshots persisted in `localStorage` with inline rename/delete, plus a single context-aware **Auto-vibe** / **Auto-vibe Layer** generator with real-time **Intensity** rescaling.
- **Multi-Track NLE Timeline & Rotatable Speed Graph:**
  - Top-down compositing across `TXT`, `SUB`, `ADJ 1–3`, `V1–V3`, and `A1–A3`, whole-timeline drag-and-drop auto-routing (drops route audio to `A1–A3` and video/image to `V1–V3` with overlap stacking), 11 GPU transitions (*Cross Dissolve*, *Dip to Black/White*, *Blur Dissolve*, *Slide*, *Wipe*, *Whip Zoom In*, *RGB Glitch Cut*), overhanging `16px` trim handles with magnetic snapping, loop/export range ruler, and full Undo/Redo.
  - **Premiere-Style Clip Speed & Speed Graph:** Right-click any video clip for one-click speed presets (`0.25×`–`4×`) with automatic same-track ripple-push, or open **Edit Speed Graph...** for an inline logarithmic speed curve aligned directly over the `A1` audio waveform—featuring flat horizontal segment dragging (`0.15×–8.0×`), source-anchored proportional clip expand/contract, per-divider **rotatable emerald ramp sticks**, GPU **Frame Blend** shutter drag, and real audio-driven **Beat Curve** sync.
- **Text, Subtitles & Kinetic Lyrics (`Text` tab):**
  - Three dedicated modes: standalone **Text** clips, **Subtitles** (with in-browser **✦ Auto-Generate Subtitles** via Whisper plus `.SRT`/`.VTT` import and `.SRT` export), and timed **Lyrics** (**Load & slice**, **Beat-slice**, **Tap-sync** `[T]`, `.TXT`/`.LRC`/`.SRT` import, or **AI sync lyrics**).
  - 18 lyric style presets—including 7 WebGL Print Looks (*Xerox Print*, *Toner Red*, *Bone Strip*, *Night Scan*, *Film Burn*, *Halftone Poster*, *Smoke Ghost*) and 6 procedural 2D FX styles (*Thermal Burn*, *Thorn Etch*, *Shatter Cut*, *CRT Phosphor*, *Melted Wax*, *Kinetic Ghost*)—30+ Google Fonts, custom `.TTF`/`.OTF` upload, **Auto-vibe** text styling, and **Apply style to all**.
- **Real-Time Engine Monitor, Cinema Fullscreen & 4 HUD Themes:**
  - Top-bar **Engine Monitor** pill & popover reporting live **FPS**, **GPU** (non-blocking `EXT_disjoint_timer_query_webgl2` with estimation fallback), **CPU** (JS main-thread + Chromium `PressureObserver`), **MEM**, automatic **HW ACCEL / SW RENDER** detection, plain-English bottleneck diagnosis, and one-click **Safe Preview** / **Restore Preview** synced to `Res: Auto / Full / 1/2 / 1/4`.
  - **Cinema Fullscreen (`F`)** with locked aspect ratios (`9:16`, `4:5`, `1:1`, `16:9`, `21:9`, `4:3`, `5:4`, `Custom`) and auto-hiding transport controls, plus 4 themes (**Emerald**, **Purple**, **Gold**, **Red**).
- **Offline GPU Export & Portable Projects:**
  - Hardware-accelerated offline **WebCodecs** export to **MP4 (`H.264 + AAC`)** or **WebM (`VP9`/`VP8 + Opus`)** with frame-for-frame preview parity, plus **Audio (`WAV 16-bit`, `44.1 / 48.0 kHz`)** mixdown.
  - Export **Full Timeline** or **Highlighted Selection** at `Canvas Size`, `720p HD`, or `1080p Full HD` (`24 / 25 / 30 / 60 FPS`, adjustable video quality & `128–320 kbps` audio) and save/reload full sessions via **Save .json** / **Load .json**.

---

## Quick Start Guide

1. **Load Audio & Visuals:** Click **Upload** on the `A1` timeline lane (or drop audio/video/image files anywhere on the timeline to auto-route and stack) to load media. In the **Stage** tab, toggle **3D stage**, and pick one of the 7 built-in scenes (including **Cymatic Beads**) or **Import .GLB / .GLTF**.
2. **Style Your Look (`FX` tab):** Toggle any of the 12 FX modules, roll a look with **Auto-vibe** + **Intensity**, save favorites using the **`+ Save`** tile in **Saved Presets**, or click **`+ Add`** on the timeline to layer GPU-blended **Adjustment Layers** (`ADJ 1–3`).
3. **Edit Timing & Speed (Timeline):** Trim clip edges with the `16px` handles, split with `S`, or right-click any video clip for quick speed presets (`0.25×`–`4×`) and **Edit Speed Graph...** (drag horizontal bars up/down for speed, slide diamonds left/right, rotate stick tips for smooth S-ramps, or click **Beat Curve** to sync to `A1`).
4. **Add Text, Subtitles, or Lyrics (`Text` tab):**
   - **Text:** Click **`+ Add Text Clip`** (or press `X` and click the stage).
   - **Subtitles:** Click **✦ Auto-Generate Subtitles** (runs locally in-browser) or **Import .SRT/.VTT**.
   - **Lyrics:** Paste lyrics or import `.TXT / .LRC / .SRT`, then align with **Load & slice**, **Beat-slice**, **Tap-sync** (`T`), or **AI sync lyrics**.
5. **Preview & Export:** Pick your aspect ratio in the viewport toolbar, press `F` for Cinema Fullscreen, and click **Export** (top-right) to render **MP4**, **WebM**, or **WAV**.

---

## Keyboard Shortcuts

| Shortcut | Action |
| :--- | :--- |
| `Space` | Play / Pause timeline (also works in Fullscreen) |
| `←` / `→` | Step `-1` / `+1` frame |
| `Shift` + `←` / `→` | Jump `-10` / `+10` frames |
| `Home` | Jump to timeline start (or loop range start) |
| `F` | Toggle Cinema Fullscreen preview |
| `G` | Cycle viewport grid (`Off` / `Rule of Thirds` / `Center + Safe` / `Fine Grid`) |
| `S` | Split clip at playhead |
| `Q` / `W` | Trim selected clip start / end to playhead (`Alt` to ripple) |
| `T` | Tap-sync next lyric clip |
| `C` | Drop camera dot at playhead (`Alt+Click` dot to toggle `Hard Cut` / `Smooth`) |
| `X` | Activate **Add text** placement tool |
| `Shift` + `Z` | Fit timeline to content |
| `Ctrl+Z` / `Cmd+Z` | Undo |
| `Ctrl+Shift+Z` / `Cmd+Shift+Z` / `Ctrl+Y` | Redo |
| `Ctrl+A` / `Cmd+A` | Select all timeline clips |
| `Delete` / `Backspace` | Delete selected Speed Graph divider or timeline clip (`Shift` for ripple delete) |
| `?` | Toggle **Help & Reference** modal |
| `Esc` | Exit Fullscreen, close open menus/modals/Engine Monitor, or clear selection |

*Timeline mouse tips: `Ctrl + Wheel` zooms the timeline, `Right-drag` or `Shift + Drag` on the ruler sets the loop/export range (double-click ruler to clear), and `Alt + Drag` moves one side of a linked video/audio clip independently or bypasses snapping.*

---

## Optional Local AI Lyric Sync Helper

For vocal-isolated forced lyric alignment (**Demucs `htdemucs`** + wordless harmonizing gate + **Whisper `stable-ts`**), run the optional local Windows helper on `http://127.0.0.1:8787`:

1. Install **Python 3.10+** with **Add Python to PATH** enabled.
2. Click **Helper** in the **Text** tab (`Lyrics` mode) to download `oscil-ai-lyric-sync.zip`, or use `start_lyric_sync.bat` and `lyric_sync_server.py` directly from this repository.
3. Double-click `start_lyric_sync.bat`—on first launch it creates `.venv`, installs CUDA PyTorch (`cu128`, with automatic CPU fallback) plus `demucs`, `openai-whisper`, `stable-ts`, `fastapi`, `uvicorn`, and `imageio-ffmpeg` (if `ffmpeg` isn't already on `PATH`).
4. Keep the terminal window open and click **AI sync lyrics** in Oscil Studio.
   - *Optional environment variables:* `OSCIL_SYNC_PORT` (default `8787`) and `OSCIL_WHISPER_MODEL` (default `small`, auto-falls back to `base`). CUDA GPUs are used automatically (`fp16` on RTX cards, `fp32` on GTX 16-series and CPU).

---

## How to Run Locally

- **Static HTTP Server (recommended):** Serve the project folder locally and open `http://localhost:8000/index.html` in **Google Chrome** or **Microsoft Edge**:
  ```bash
  python -m http.server 8000
  # or
  npx serve .
  ```
- **Direct Open:** You can also double-click `index.html` directly in Chrome or Edge (serving over `http://localhost` is recommended so ES module imports, WebCodecs muxers, and in-browser Whisper behave consistently).

---

## Browser Support, Privacy & Limitations

- **100% Client-Side & Private:** Audio, video, photos, `.GLB`/`.GLTF` models, and `.json` projects stay completely on your machine—nothing is uploaded to a remote server. Saved Presets, HUD theme, and layout sizes are stored locally in `localStorage`.
- **Recommended Browsers & Hardware Acceleration:** Desktop **Google Chrome** or **Microsoft Edge** with **Hardware Acceleration** enabled deliver the best WebGL2 performance and full offline GPU **WebCodecs** (`MP4` / `WebM`) export. If software rendering (`SwiftShader` / `llvmpipe`) is detected, **Engine Monitor** flags it and offers one-click **Safe Preview** (preview scaling only; exports always render at full quality).
- **Export Engine & Memory Limits:** Primary video export uses offline **WebCodecs** (`mp4-muxer@5.1.3` / `webm-muxer@5.1.3` loaded from jsDelivr with `esm.sh` and `unpkg.com` fallbacks). On browsers without WebCodecs support, Oscil automatically falls back to silent in-browser `MediaRecorder` export. Because exports are muxed in memory (`ArrayBufferTarget`), practical max export length depends on available browser RAM rather than a fixed timer cap.
- **CDN Dependencies & Offline Fallbacks:** Three.js `0.187.0` (`cdn.jsdelivr.net`) and Google Fonts load from public CDNs; in-browser Whisper (`@xenova/transformers@2.17.2` / `@huggingface/transformers@3`) downloads only on demand if you run **✦ Auto-Generate Subtitles**. If the Three.js CDN is unavailable offline, *The Ashen Canopy* and `.GLB`/`.GLTF` import automatically fall back to built-in WebGL shader scenes (and *Cymatic Beads* seamlessly uses its built-in WebGL1 GPGPU renderer).
