# Naruto — Shinobi AR Engine

A real-time, Naruto-inspired anime VFX application built with **Python, OpenCV,
MediaPipe and NumPy**. Track your hand with a webcam and generate jutsu in real
time — Rasengan, Chidori, Shadow Clone and Rasenshuriken — rendered
procedurally. No game engine, no Three.js, no prerecorded animation; everything
is live-tracked and CPU-side.

## Features

| Technique | Hand sign (hold to toggle) | Visual |
|---|---|---|
| **Rasengan** | Open palm `(1,1,1,1,1)` | Rotating blue chakra sphere above the palm, multiple rotating particle layers, swirling energy ribbons, bright white-blue pulsating core, smooth palm follow |
| **Chidori** | Pistol / thumb+index `(1,1,0,0,0)` | Electric-blue jagged lightning around the hand, branching bolts via procedural geometry, random electric arcs, sparks & glowing particles, bursts on fast thrusts |
| **Shadow Clone** | Ram sign / index+middle `(0,1,1,0,0)` | Webcam frame buffering, multiple translucent copies of your movement, blue-white energy outlines, smooth alpha decay |
| **Rasenshuriken** | Fist `(0,0,0,0,0)` | Rotating multi-bladed energy structure, circular motion trails, spinning projectile that launches on a fast forward thrust, dramatic release animation |

Visual quality: layered glow (additive bloom), motion blur, procedural particles,
animated geometry and additive blending — aimed at realistic live-action anime
VFX rather than flat cartoons.

## Tech stack

Python 3.10+, OpenCV (`cv2`), NumPy, MediaPipe. Optional Pygame for interface
rendering (core engine does not require it).

## Quick start

```bash
cd naruto_shinobi_ar_engine
chmod +x run.sh setup.sh
./run.sh              # webcam mode
./run.sh --demo       # synthetic hand, no camera needed
./run.sh --style chidori
./run.sh --width 960 --height 540
```

Manual equivalent:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py --demo
```

## Controls

| Key | Action |
|---|---|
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

**Gestures:** Hold the hand sign for a technique's hold time to activate or
deactivate it. A badge shows the active jutsu. The demo mode (`--demo`) cycles
through all signs automatically so every technique can be exercised without a
webcam.

## Demo mode

`--demo` runs the full pipeline (tracker → gesture recognition → effect →
particles → HUD) with a synthetic orbiting hand that periodically changes sign.
This lets you verify every technique, burst and release without a camera.

## Project layout

```
naruto_shinobi_ar_engine/
├── main.py              # Entry point (live webcam mode)
├── run.sh               # One-command launcher (creates .venv, installs deps, runs)
├── setup.sh             # Setup only (.venv + deps)
├── requirements.txt     # Python dependencies
├── README.md            # This file
├── .gitignore
├── captures/            # Screenshots (press s)
├── recordings/          # Video recordings (press r)
└── naruto_ar/
    ├── __init__.py
    ├── config.py        # Tunable constants, palettes, hand-sign definitions
    ├── tracker.py       # MediaPipe hands wrapper + smoothing + GestureRecognizer + SyntheticHand
    ├── particles.py     # CPU-light particle system
    ├── renderer.py      # RGBA composite + additive bloom + motion blur
    ├── ui.py            # Dark anime HUD
    ├── app.py           # Main loop, keys, recording
    ├── run.py           # Alternate entry point
    └── effects/
        ├── __init__.py
        ├── base.py      # Shared VFX helpers (lightning arcs, glow rings, trails)
        ├── rasengan.py
        ├── chidori.py
        ├── shadow_clone.py
        └── rasenshuriken.py
```

Rendering pipeline per frame:

```
camera frame -> MediaPipe hands -> gesture recognition ->
effect (procedural geometry + particles) -> RGBA overlay ->
alpha composite -> Gaussian bloom -> motion blur -> HUD -> display / record
```

## Performance notes (low-end / 4 GB RAM)

- Default resolution 960×540 (override with `--width`/`--height`).
- Particle cap ~700; trails capped at 60 points; shadow-clone buffer holds at
  most 10 frames; bloom is a single Gaussian blur per frame.
- If FPS drops, lower resolution, disable bloom (`--no-bloom`), or reduce
  density with `D`.
- MediaPipe Hands runs on CPU; no GPU required.

## Requirements

Python 3.10+, `opencv-python`, `numpy`, `mediapipe` (see `requirements.txt`).
A webcam is required for real hand tracking; `--demo` works without one.

## License

MIT
