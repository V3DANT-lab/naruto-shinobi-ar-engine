"""Main application loop for the Naruto Shinobi AR Engine."""

from __future__ import annotations

import argparse
import os
import time

import cv2
import numpy as np

from . import TECHNIQUES
from .config import (
    DENSITY_DEFAULT, FRAME_HEIGHT, FRAME_WIDTH, INTENSITY_DEFAULT,
    TARGET_FPS, TECHNIQUE_KEYS, TECHNIQUE_NAMES,
)
from .effects.chidori import ChidoriEffect
from .effects.rasengan import RasenganEffect
from .effects.rasenshuriken import RasenshurikenEffect
from .effects.shadow_clone import ShadowCloneEffect
from .particles import ParticleSystem
from .renderer import Renderer
from .tracker import GestureRecognizer, HandTracker, SyntheticHand
from .ui import draw_hud

EFFECT_CLASSES = {
    "rasengan": RasenganEffect,
    "chidori": ChidoriEffect,
    "shadow_clone": ShadowCloneEffect,
    "rasenshuriken": RasenshurikenEffect,
}


def parse_args():
    p = argparse.ArgumentParser(description="Naruto — Shinobi AR Engine")
    p.add_argument("--camera", type=int, default=0, help="camera index")
    p.add_argument("--width", type=int, default=FRAME_WIDTH)
    p.add_argument("--height", type=int, default=FRAME_HEIGHT)
    p.add_argument("--demo", action="store_true",
                   help="synthetic hand (no webcam; cycles through signs)")
    p.add_argument("--style", type=str, default="rasengan",
                   choices=TECHNIQUES, help="initial technique")
    p.add_argument("--no-bloom", action="store_true",
                   help="disable the bloom blur pass")
    p.add_argument("--record-dir", default="recordings")
    return p.parse_args()


def main() -> int:
    args = parse_args()
    w, h = args.width, args.height
    renderer = Renderer(w, h,
                        bloom_strength=0.0 if args.no_bloom else 0.65,
                        motion_blur=0.30)
    particles = ParticleSystem()
    effects = {tid: cls(particles) for tid, cls in EFFECT_CLASSES.items()}
    for tid, eff in effects.items():
        eff.key = tid
    recognizer = GestureRecognizer()

    if args.demo:
        tracker = SyntheticHand(w, h)
        cap = None
    else:
        tracker = HandTracker(max_hands=2)
        cap = cv2.VideoCapture(args.camera)
        if not cap.isOpened():
            print(f"[!] Cannot open camera {args.camera} — falling back to demo mode")
            tracker = SyntheticHand(w, h)
            cap = None

    writer = None
    record_path = None
    fps_actual = float(TARGET_FPS)
    show_help = True
    intensity = INTENSITY_DEFAULT
    density = DENSITY_DEFAULT
    frame_times = []
    running = True
    last_t = time.perf_counter()
    technique = args.style
    active_technique = args.style
    effects[active_technique].active = True
    last_sign_hint = ""
    sign_hint_ttl = 0.0

    try:
        while running:
            t0 = time.perf_counter()
            if cap is not None:
                ok, frame = cap.read()
                if not ok:
                    print("[!] Frame read failed")
                    break
                frame = cv2.resize(frame, (w, h))
                frame = cv2.flip(frame, 1)  # mirror / selfie view
            else:
                frame = np.zeros((h, w, 3), dtype=np.uint8)
                for x in range(0, w, 80):
                    cv2.line(frame, (x, 0), (x, h), (18, 18, 24), 1)
                for y in range(0, h, 80):
                    cv2.line(frame, (0, y), (w, y), (18, 18, 24), 1)

            hands = tracker.process(frame)
            now = time.perf_counter()
            triggered = recognizer.update(hands, now)
            if recognizer.active_technique is not None:
                active_technique = recognizer.active_technique
                technique = active_technique
                if triggered == active_technique:
                    last_sign_hint = f"Jutsu: {TECHNIQUE_NAMES.get(active_technique, active_technique)}"
                    sign_hint_ttl = now + 2.5
            sign_hint = last_sign_hint if now < sign_hint_ttl else ""

            dt = min(0.05, max(0.001, now - last_t))
            last_t = now
            for eff in effects.values():
                eff.active = (eff.key == active_technique)
                eff.intensity = intensity
                eff.density = density
                eff.update(hands, dt, (h, w))
            effects["shadow_clone"].buffer_frame(frame)
            particles.update(dt)

            renderer.reset_overlay()
            particles.draw(renderer.overlay, intensity)
            active = effects.get(active_technique)
            if active:
                active.draw(renderer.overlay)
                active.post_draw(renderer.overlay, hands)
            out = renderer.composite(frame)

            for hand in hands:
                if hand.landmarks:
                    for p in hand.landmarks:
                        cv2.circle(out, (int(p[0]), int(p[1])), 2,
                                   (255, 255, 255), -1, cv2.LINE_AA)

            fps = 1.0 / max(dt, 1e-4)
            frame_times.append(t0)
            frame_times = frame_times[-30:]
            if len(frame_times) > 1:
                fps_actual = len(frame_times) / max(1e-4,
                                                    frame_times[-1] - frame_times[0])
            else:
                fps_actual = fps
            technique_idx = TECHNIQUES.index(technique) if technique in TECHNIQUES else 0
            out = draw_hud(out, fps_actual, technique, technique_idx,
                           len(hands), intensity, density,
                           writer is not None, show_help,
                           sign_hint=sign_hint, active=active_technique)

            if writer is not None:
                writer.write(out)
            cv2.imshow("Naruto — Shinobi AR Engine", out)

            key = cv2.waitKey(1) & 0xFF
            if key in TECHNIQUE_KEYS:
                technique = TECHNIQUE_KEYS[key]
                active_technique = technique
                recognizer.active_technique = technique
                for eff in effects.values():
                    eff.active = False
                effects[technique].active = True
                effects[technique].reset()
                particles.clear()
                last_sign_hint = f"Selected: {technique.replace('_', ' ').title()}"
                sign_hint_ttl = now + 2.0
            elif key in (ord("+"), ord("=")):
                intensity = min(2.0, intensity + 0.1)
            elif key in (ord("-"), ord("_")):
                intensity = max(0.2, intensity - 0.1)
            elif key == ord("d"):
                density = min(2.0, density + 0.1) if density < 2.0 else 0.2
            elif key == ord("D"):
                density = max(0.2, density - 0.1) if density > 0.2 else 2.0
            elif key == ord("r"):
                if writer is None:
                    os.makedirs(args.record_dir, exist_ok=True)
                    record_path = os.path.join(
                        args.record_dir,
                        time.strftime("naruto_%Y%m%d_%H%M%S.avi"))
                    writer = cv2.VideoWriter(
                        record_path, cv2.VideoWriter_fourcc(*"MJPG"),
                        fps_actual, (w, h))
                    print(f"[rec] writing {record_path}")
                else:
                    writer.release()
                    writer = None
                    print(f"[rec] saved {record_path}")
            elif key == ord("s"):
                os.makedirs("captures", exist_ok=True)
                path = os.path.join("captures",
                                    time.strftime("jutsu_%Y%m%d_%H%M%S.png"))
                cv2.imwrite(path, out)
                print(f"[shot] {path}")
            elif key == ord("h"):
                show_help = not show_help
            elif key in (ord("q"), 27):
                running = False
    finally:
        if writer is not None:
            writer.release()
        if cap is not None:
            cap.release()
        if hasattr(tracker, "close"):
            tracker.close()
        cv2.destroyAllWindows()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
