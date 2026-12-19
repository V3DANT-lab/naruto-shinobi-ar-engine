<p align="center">
  <h1 align="center">🌀 Naruto — Shinobi AR Engine</h1>
  <p align="center">
    Turn your webcam into a chakra-channeling device. Hold a hand sign and summon
    Rasengan, Chidori, Shadow Clone, and Rasenshuriken — rendered live, procedurally,
    with Python, OpenCV, MediaPipe, and NumPy. No game engine. No baked assets. Just
    real-time anime VFX, CPU-side.
  </p>
</p>

<p align="center">
  <a href="https://github.com/V3DANT-lab/naruto-shinobi-ar-engine"><img src="https://img.shields.io/badge/View%20on-GitHub-181717?style=for-the-badge&logo=github" alt="GitHub"/></a>
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python"/>
  <img src="https://img.shields.io/badge/OpenCV-cv2-5C3EE8?style=for-the-badge" alt="OpenCV"/>
  <img src="https://img.shields.io/badge/MediaPipe-Hands-4CAF50?style=for-the-badge" alt="MediaPipe"/>
  <img src="https://img.shields.io/badge/NumPy-013243?style=for-the-badge&logo=numpy" alt="NumPy"/>
  <img src="https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge" alt="License"/>
  <img src="https://img.shields.io/badge/Platform-Linux-lightgrey?style=for-the-badge" alt="Linux"/>
</p>

---

## 📺 Visual Preview

No pre-rendered videos — every frame is generated live from your webcam. Press `s` in the running app to capture a screenshot to `captures/`, or run the demo without a camera:

```bash
./run.sh --demo
```

The demo cycles through all four hand signs automatically so you can see each jutsu, burst, and release without a webcam.

---

## 📖 About

**Naruto — Shinobi AR Engine** is a real-time anime jutsu simulator built entirely with computer vision and procedural graphics. It tracks your hand via MediaPipe, classifies the sign you're holding, and renders the corresponding Naruto-inspired technique on top of the camera feed — a rotating Rasengan above your palm, jagged Chidori lightning, translucent Shadow Clones echoing your movement, or a spinning Rasenshuriken launching toward the lens.

Everything is CPU-side and tuned for low-end Linux hardware (4 GB RAM). No game engine, no Three.js, no prerecorded animation — just live-tracked, procedurally rendered anime VFX.

---

## 🥷 Techniques

Hold the hand sign to activate a technique. A badge shows the active jutsu.

| Technique | Hand sign (hold to toggle) | Visual |
|-----------|----------------------------|--------|
| **Rasengan** 🌀 | Open palm `(1,1,1,1,1)` | Rotating blue chakra sphere above the palm, multiple rotating particle layers, swirling energy ribbons, bright white-blue pulsating core |
| **Chidori** ⚡ | Pistol / thumb + index `(1,1,0,0,0)` | Electric-blue jagged lightning around the hand, branching bolts via procedural geometry, random arcs, sparks & glowing particles |
| **Shadow Clone** 👥 | Ram sign / index + middle `(0,1,1,0,0)` | Webcam frame buffering, multiple translucent copies of your movement, blue-white energy outlines, smooth alpha decay |
| **Rasenshuriken** 💨 | Fist `(0,0,0,0,0)` | Rotating multi-bladed energy structure, circular motion trails, spinning projectile that launches on a fast forward thrust |

Visual quality: layered additive bloom, motion blur, procedural particles, animated geometry — realistic live-action anime VFX rather than flat cartoons.

---

## 🛠 Technology Stack

<p align="center">
  <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python"/>
  <img src="https://img.shields.io/badge/OpenCV-5C3EE8?style=for-the-badge" alt="OpenCV"/>
  <img src="https://img.shields.io/badge/NumPy-013243?style=for-the-badge&logo=numpy" alt="NumPy"/>
  <img src="https://img.shields.io/badge/MediaPipe-4CAF50?style=for-the-badge" alt="MediaPipe"/>
  <img src="https://img.shields.io/badge/Pygame-181818?style=for-the-badge&logo=pygame" alt="Pygame (optional)"/>
  <img src="https://img.shields.io/badge/Linux-lightgrey?style=for-the-badge" alt="Linux"/>
</p>

| Layer | Technology | Role |
|-------|-----------|------|
| Language | Python 3.10+ | Application logic |
| Computer Vision | OpenCV (`cv2`) | Camera capture, compositing, blur, display |
| Hand Tracking | MediaPipe Hands | 21 landmarks per hand, gesture classification |
| Math / Arrays | NumPy | Vectorized particle & geometry math |
| UI Rendering | Pygame (optional) | Interface rendering; core engine does not require it |

---

## ⚙️ How It Works

```
camera frame → MediaPipe hands → gesture recognition →
effect (procedural geometry + particles) → RGBA overlay →
alpha composite → Gaussian bloom → motion blur → HUD → display / record
```

1. **Tracking** — MediaPipe extracts 21 hand landmarks per frame, smoothed for stability.
2. **Gesture Recognition** — Finger-extension geometry classifies the held hand sign into one of four jutsu.
3. **Effects** — Each technique owns a particle system and draws additive geometry (rings, arcs, ribbons, cores) onto an RGBA layer.
4. **Rendering** — Additive bloom, Gaussian blur, and motion blur are composited over the camera frame with a dark anime HUD.

---

## 🗂 Project Structure

```
naruto_shinobi_ar_engine/
├── main.py              # Entry point (live webcam mode)
├── run.sh               # One-command launcher (venv + deps + run)
├── setup.sh             # Setup only (.venv + deps)
├── requirements.txt     # Python dependencies
├── README.md            # This file
├── .gitignore
├── captures/            # Screenshots (press s) — gitignored
├── recordings/          # Video recordings (press r) — gitignored
└── naruto_ar/
    ├── __init__.py
    ├── app.py           # Main loop, keys, recording
    ├── config.py        # Tunable constants, palettes, hand-sign definitions
    ├── run.py           # Alternate entry point
    ├── tracker.py       # MediaPipe hands wrapper + smoothing + SyntheticHand
    ├── particles.py     # CPU-light particle system
    ├── renderer.py      # RGBA composite + additive bloom + motion blur
    ├── ui.py            # Dark anime HUD
    └── effects/
        ├── __init__.py
        ├── base.py      # Shared VFX helpers (lightning arcs, glow rings, trails)
        ├── rasengan.py
        ├── chidori.py
        ├── shadow_clone.py
        └── rasenshuriken.py
```

---

## 🚀 Installation & Setup

### One command (recommended)

```bash
git clone https://github.com/V3DANT-lab/naruto-shinobi-ar-engine.git
cd naruto-shinobi-ar-engine
chmod +x run.sh setup.sh
./run.sh              # webcam mode
./run.sh --demo       # synthetic hand, no camera needed
./run.sh --style chidori
./run.sh --width 960 --height 540
```

`run.sh` creates the virtualenv, installs dependencies on first run, and launches the app.

### Manual setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py --demo
```

**Requirements:** Python 3.10+, `opencv-python`, `numpy`, `mediapipe` (see `requirements.txt`).  
A webcam is required for real hand tracking; `--demo` works without one.

---

## 🎮 Controls

| Key | Action |
|-----|--------|
| `1` | Select / activate Rasengan |
| `2` | Select / activate Chidori |
| `3` | Select / activate Shadow Clone |
| `4` | Select / activate Rasenshuriken |
| `+` `-` | Effect intensity up / down |
| `d` `D` | Particle density up / down |
| `r` | Start / stop recording (`recordings/*.avi`) |
| `s` | Screenshot (`captures/*.png`) |
| `h` | Toggle help bar |
| `q` / `Esc` | Quit |

**Gestures:** Hold the hand sign for a technique's hold time to activate or deactivate it. The demo mode (`--demo`) cycles through all signs automatically so every technique can be exercised without a camera.

---

## ⚡ Performance Notes (low-end / 4 GB RAM)

- Default resolution **960×540** (override with `--width`/`--height`).
- Particle cap ~700; trails capped at 60 points; shadow-clone buffer holds at most 10 frames; bloom is a single Gaussian blur per frame.
- If FPS drops, lower resolution, disable bloom (`--no-bloom`), or reduce density with `D`.
- MediaPipe Hands runs on CPU; no GPU required.

---

## 🗺 Roadmap

- Add more jutsu techniques (e.g., Eight Trigrams, Flying Thunder God)
- Add sound effects per jutsu release
- Add a settings menu to tweak particle counts and bloom live
- Export recorded sessions as shareable clips

---

## 🤝 Contributing

1. Fork the repository.
2. Create a feature branch (`git checkout -b feature/your-feature`).
3. Commit your changes (`git commit -m "Add: your feature"`).
4. Push to the branch (`git push origin feature/your-feature`).
5. Open a Pull Request.

Please keep changes consistent with the procedural, engine-free design philosophy and document any new hand signs or effects.

---

## 📄 License & Acknowledgements

Distributed under the **MIT License**. See `LICENSE` for details.

Built with Python, OpenCV, MediaPipe, and NumPy. Inspired by the Naruto anime universe. This is a fan project and is not affiliated with or endorsed by the original creators.

---

<p align="center">
  <b>Believe it!</b> 🍥 — Turn your hands into jutsu.
</p>

<p align="center">
  <a href="https://github.com/V3DANT-lab/naruto-shinobi-ar-engine">🔗 Repository</a> ·
  <a href="https://github.com/V3DANT-lab/naruto-shinobi-ar-engine/issues">🐛 Report Bug</a> ·
  <a href="https://github.com/V3DANT-lab/naruto-shinobi-ar-engine/requests">✨ Request Feature</a>
</p>
