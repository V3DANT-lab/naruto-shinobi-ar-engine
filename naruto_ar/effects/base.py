"""Base effect + shared procedural VFX helpers for Naruto techniques.

Every effect draws into an RGBA overlay (pre-multiplied alpha style) which the
Renderer composites onto the camera frame with bloom and motion blur.
"""

from __future__ import annotations

import math
import random
from collections import deque

import cv2
import numpy as np

from ..config import MAX_TRAIL_POINTS
from ..particles import ParticleSystem
from ..tracker import HandState


def _arr(pts) -> np.ndarray:
    return np.array(pts, dtype=np.int32).reshape(-1, 1, 2)


def taper_widths(n: int, base: float, min_w: float = 1.0) -> list[float]:
    """Widths that taper toward the tail (oldest end)."""
    if n <= 1:
        return [base]
    return [min_w + (base - min_w) * (i / (n - 1)) for i in range(n)]


def jagged_arc(p0, p1, segs: int = 6, jitter: float = 14.0, rng=random):
    """Polyline from p0 to p1 with random perpendicular offsets (lightning)."""
    x0, y0 = p0
    x1, y1 = p1
    dx, dy = x1 - x0, y1 - y0
    ln = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / ln, dx / ln
    pts = [(x0, y0)]
    for i in range(1, segs):
        t = i / segs
        # jitter biggest near the middle, tapering to the ends
        off = rng.uniform(-jitter, jitter) * (1.0 - abs(t - 0.5) * 1.2)
        pts.append((x0 + dx * t + nx * off, y0 + dy * t + ny * off))
    pts.append((x1, y1))
    return pts


def rotate_point(cx, cy, x, y, angle):
    """Rotate point (x,y) around (cx,cy) by angle (radians)."""
    ca, sa = math.cos(angle), math.sin(angle)
    dx, dy = x - cx, y - cy
    return cx + dx * ca - dy * sa, cy + dx * sa + dy * ca


class Effect:
    """Base effect: keeps per-hand trails and draws into an RGBA overlay."""

    name = "base"

    def __init__(self, particles: ParticleSystem, intensity: float = 1.0,
                 density: float = 1.0):
        self.particles = particles
        self.intensity = intensity
        self.density = density
        self.trails: dict[int, deque] = {}   # id(hand) -> deque of (x,y)
        self.age: dict[int, float] = {}      # seconds since last seen
        self.t = 0.0                         # effect-local animation time

    # -- lifecycle ------------------------------------------------------
    def update(self, hands: list[HandState], dt: float,
               frame_shape: tuple[int, int]) -> None:
        self.t += dt
        self._decay_trails(hands, dt)
        for hand in hands:
            self._push_trail(hand)

    def draw(self, overlay: np.ndarray) -> None:
        pass

    def post_draw(self, overlay: np.ndarray, hands: list[HandState]) -> None:
        """Optional extra pass that needs access to current hands."""

    def reset(self) -> None:
        self.trails.clear()
        self.age.clear()
        self.t = 0.0

    # -- shared trail bookkeeping ---------------------------------------
    def _push_trail(self, hand: HandState, max_len: int = MAX_TRAIL_POINTS) -> deque:
        key = id(hand)
        trail = self.trails.get(key)
        if trail is None:
            trail = deque(maxlen=max_len)
            for p in list(hand.history)[-max_len:]:
                trail.append(p)
            self.trails[key] = trail
        else:
            wx, wy = hand.wrist
            if not trail or (abs(trail[-1][0] - wx) > 0.5 or
                             abs(trail[-1][1] - wy) > 0.5):
                trail.append((wx, wy))
        self.age[key] = 0.0
        return trail

    def _decay_trails(self, hands: list[HandState], dt: float,
                      max_idle: float = 0.35) -> None:
        live = {id(h) for h in hands}
        for key in list(self.trails.keys()):
            if key in live:
                self.age[key] = 0.0
            else:
                self.age[key] = self.age.get(key, 0.0) + dt
                if self.age[key] > max_idle:
                    del self.trails[key]
                    self.age.pop(key, None)

    # -- shared drawing helpers -----------------------------------------
    @staticmethod
    def draw_glow_circle(overlay, center, radius, color_bgr, alpha=200,
                         soft_steps: int = 3):
        """Concentric soft-edged circles for a volumetric glow."""
        cx, cy = int(center[0]), int(center[1])
        for s in range(soft_steps, 0, -1):
            r = max(1, int(radius * (0.35 + 0.65 * (s / soft_steps))))
            a = int(alpha * (0.25 + 0.15 * (s / soft_steps)))
            cv2.circle(overlay, (cx, cy), r, (*color_bgr, a), -1, cv2.LINE_AA)

    @staticmethod
    def draw_ring(overlay, center, radius, color_bgr, alpha=180,
                  thickness=2, start_angle=0.0, sweep=math.pi * 2):
        cx, cy = int(center[0]), int(center[1])
        cv2.ellipse(overlay, (cx, cy), (int(radius), int(radius)), 0,
                    math.degrees(start_angle), math.degrees(sweep),
                    (*color_bgr, alpha), thickness, cv2.LINE_AA)

    @staticmethod
    def draw_arc(overlay, p0, p1, color_bgr, alpha=230, thickness=2,
                 segs=8, jitter=10.0):
        pts = jagged_arc(p0, p1, segs=segs, jitter=jitter)
        arr = _arr(pts)
        cv2.polylines(overlay, [arr], False, (*color_bgr, alpha),
                      max(1, int(thickness)), cv2.LINE_AA)
