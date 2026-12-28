# Oscil Studio v2.0.0

A GPU-accelerated, audio-reactive 3D stage, WebGL FX compositor, and multi-track NLE video studio built for music visuals, lyric videos, and reels. Edit directly in your browser with zero install, or use the Windows Desktop edition for native GPU FFmpeg exporting and zero-relink workflows.

**Live Browser App (GitHub Pages):** https://law-city.github.io/oscil-studio/

---

## What's New in v2.0.0

* **Dynamic Multi-Track Compositor (`V1–V16` & `ADJ 1–10`):** Stack up to 16 video/media/vector tracks and 10 adjustment layers with blend modes, clip-edge transitions, speed curves, and ping-pong WebGL compositing.
* **Modular Duplicate-Stackable FX:** Stack multiple instances of the same effect (e.g., `Glow #1` + `Glow #2`), reorder, duplicate, copy/paste FX across clips (`Ctrl+Shift+C` / `Ctrl+Shift+V`), and keyframe each instance independently.
* **After Effects–Style Live Text Engine:** Live Text-to-FBO rendering lets you drag Glow, Glitch, and other shaders directly onto text with crisp transparent edges, **Pre-FX Solidize**, **Alpha & Luma Track Mattes**, **Range Selectors** (character/word animation), and `.TTF`/`.OTF` custom font uploads.
* **GPU Vector, Masking & Drawing Tools:**
  * **Pen / Bézier Mask (`G`):** Multi-path masking (`Add` / `Subtract` / `Intersect`) with real-time GPU feathering, expansion, invert, and mask path keyframes on Video, Text, and ADJ layers.
  * **Shape Layers (`U`):** Rectangles, ellipses, polygons, stars, and custom paths with keyframeable **Trim Path (`Start` / `End` / `Offset`)**.
  * **Freehand Brush (`B`):** Paint directly on the stage with animated **Write-On** playback and per-stroke FX.
* **3D Stage Clips & Shaders:** Built-in procedural 3D scenes (`Ashen Canopy`, `Hollow Monoliths`, `Prism Crystal`, `Aurora Veil`, `Cymatic Beads`, `The Subtle Abyss`) plus offline Three.js / Draco `.glb` support, camera orbit controls, and 3D keyframes.
* **Upgraded Workspace & Viewport Tools:** Smooth scroll-wheel canvas zoom (`25%–400%`), dedicated **Select (`V`)**, **Hand (`H`)**, **Zoom (`Z`)**, **Crop (`C`)** with 8 draggable handles, **Type (`T`)**, **Obsidian** & **Glacier Sky** themes, custom FPS, and `0–500%` clip scaling.
* **Self-Contained Browser Export:** Bundled local `mp4-muxer` and `webm-muxer` for offline-capable WebCodecs **MP4**, **WebM**, and **WAV** exports with full audio—no external CDN required.

---

## Core Editing Features

* **Audio Reactivity & Beat-Synced Auto-Cut:** Drive visuals from live audio frequencies or auto-slice video clips to the detected BPM of your track.
* **Auto-Vibe & Quick Presets:** One-click modular FX generation for clips, adjustment layers, and kinetic text.
* **5 Aspect Ratios:** Instant switching between `16:9`, `9:16`, `1:1`, `4:3`, and `5:4`.
* **Project Save & Reload (`schemaVersion: 2`):** Save and reload full multi-track timelines, keyframes, masks, shapes, and text layers as portable `.json` files.

---

## Browser App vs. Windows Desktop App

| Capability | Browser App (GitHub Pages) | Windows Desktop App (`.exe`) |
|---|---|---|
| Full v2.0 WebGL Engine, FX, Text, Masks, Shapes, Brush & 3D | Yes | Yes |
| Video Export | Offline GPU WebCodecs (MP4 / WebM / WAV) | Native GPU FFmpeg (NVENC/AMF) + WebCodecs |
| Fonts | Built-in + `.TTF`/`.OTF` upload | Automatic Windows System Fonts (`fontdb`) |
| Project Media Handling | IndexedDB cache + manual relink | Direct hard-drive streaming, auto-relink & FFmpeg proxies |
| Live Hardware Telemetry | — | Topbar CPU & RAM monitor |

---

## Optional: Local AI Lyric Sync Helper

To auto-align lyrics to audio using Whisper, run the included local Python helper alongside the editor:

1. Run `start_lyric_sync.bat` (or `python lyric_sync_server.py`).
2. Open the **Lyrics** tab inside Oscil Studio and click **AI Sync**.

---

## Tech Stack

* **Core Engine:** Vanilla JavaScript, HTML5/CSS3, WebGL & Custom GLSL Shaders, HTML5 2D Canvas, Three.js + Draco, Web Audio API, WebCodecs API, Vite & Vitest.
* **Windows Desktop Edition:** Tauri, Rust, bundled FFmpeg, `fontdb`, NSIS.
* **Optional AI Lyric Sync:** Python, FastAPI, Whisper (`stable-ts`).

---

## License

MIT License — see [`LICENSE`](LICENSE) and [`THIRD_PARTY.md`](THIRD_PARTY.md) for details.
