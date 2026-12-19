"""Chidori — electric blue lightning around the hand.

Features:
- Jagged branching lightning bolts using procedural geometry.
- Random electric arcs that fork from bolt midpoints.
- Small sparks and glowing particles, denser when the hand moves fast.
- Reacts to hand movement speed (bursts on quick thrusts).
"""

from __future__ import annotations

import math
import random

import cv2
import numpy as np

from ..config import (
    NARUTO_CYAN, NARUTO_CORE, NARUTO_WHITE,
    CHIDORI_ARC_LENGTH, CHIDORI_BRANCH_COUNT, CHIDORI_SPARK_RATE,
    CHIDORI_FOLLOW_ALPHA,
)
from .base import Effect, jagged_arc


class ChidoriEffect(Effect):
    name = "Chidori"

    def __init__(self, particles, intensity=1.0, density=1.0):
        super().__init__(particles, intensity, density)
        self.active = False
        self.pos = np.array([0.0, 0.0], dtype=np.float32)
        self.target = np.array([0.0, 0.0], dtype=np.float32)
        self.arcs: list[tuple[list, float]] = []   # (pts, ttl)
        self.flashes: list[tuple[float, float, float]] = []  # x, y, ttl
        self._cooldown = 0.0

    def update(self, hands, dt, frame_shape):
        super().update(hands, dt, frame_shape)
        if not self.active:
            return
        h, w = frame_shape

        if hands:
            self.target = np.array(hands[0].wrist, dtype=np.float32)
        self.pos += (self.target - self.pos) * CHIDORI_FOLLOW_ALPHA
        self.pos[0] = float(np.clip(self.pos[0], 20, w - 20))
        self.pos[1] = float(np.clip(self.pos[1], 20, h - 20))

        self._cooldown = max(0.0, self._cooldown - dt)

        hand = hands[0] if hands else None
        speed = hand.speed if hand else 0.0
        density = max(0.2, self.density)

        # Continuous main bolts radiating from the hand.
        n_bolts = int(CHIDORI_BRANCH_COUNT * density * self.intensity)
        for _ in range(n_bolts):
            ang = random.uniform(0, math.pi * 2)
            ln = random.uniform(CHIDORI_ARC_LENGTH * 0.5, CHIDORI_ARC_LENGTH) * self.intensity
            ex = float(self.pos[0] + math.cos(ang) * ln)
            ey = float(self.pos[1] + math.sin(ang) * ln)
            self.arcs.append((jagged_arc((float(self.pos[0]), float(self.pos[1])),
                                         (ex, ey), segs=7, jitter=ln * 0.16),
                              random.uniform(0.08, 0.18)))
            # fork from midpoint
            if random.random() < 0.55:
                mx = float(self.pos[0] + math.cos(ang) * ln * 0.5)
                my = float(self.pos[1] + math.sin(ang) * ln * 0.5)
                bang = ang + random.choice([-1, 1]) * random.uniform(0.4, 1.4)
                bln = ln * random.uniform(0.25, 0.55)
                self.arcs.append((jagged_arc((mx, my),
                                             (mx + math.cos(bang) * bln,
                                              my + math.sin(bang) * bln),
                                             segs=5, jitter=bln * 0.22),
                                  random.uniform(0.06, 0.14)))

        # Random ambient arcs around the hand while active.
        if random.random() < 0.18 * density:
            ang = random.uniform(0, math.pi * 2)
            ln = random.uniform(40, 100) * self.intensity
            ex = float(self.pos[0] + math.cos(ang) * ln)
            ey = float(self.pos[1] + math.sin(ang) * ln)
            self.arcs.append((jagged_arc((float(self.pos[0]), float(self.pos[1])),
                                         (ex, ey), segs=6, jitter=ln * 0.25),
                              random.uniform(0.05, 0.12)))

        # Spark particles trailing the hand / bolts.
        if speed > 2.0:
            for _ in range(int(CHIDORI_SPARK_RATE * density)):
                ang = random.uniform(0, math.pi * 2)
                sp = random.uniform(2, 8) + speed * 0.25
                self.particles.spawn(
                    float(self.pos[0] + random.uniform(-10, 10)),
                    float(self.pos[1] + random.uniform(-10, 10)),
                    vx=math.cos(ang) * sp, vy=math.sin(ang) * sp,
                    life=random.uniform(0.12, 0.35),
                    size=random.uniform(1.5, 3.5) * self.intensity,
                    color=random.choice([NARUTO_CYAN, (255, 255, 255), NARUTO_CORE]),
                    gravity=0.0, drag=0.90, grow=-1.5,
                )

        # Fast thrust -> white-hot burst.
        if speed > 30.0 and self._cooldown <= 0:
            self._burst(float(self.pos[0]), float(self.pos[1]), speed)
            self._cooldown = 0.15

        # Decay transients.
        self.arcs = [(p, ttl - dt) for p, ttl in self.arcs if ttl - dt > 0]
        self.flashes = [(x, y, ttl - dt) for x, y, ttl in self.flashes if ttl - dt > 0]

    def _burst(self, x, y, speed):
        n = int(10 * self.intensity)
        for _ in range(n):
            ang = random.uniform(0, math.pi * 2)
            ln = random.uniform(50, 150) * self.intensity
            self.arcs.append((jagged_arc((x, y),
                                         (x + math.cos(ang) * ln,
                                          y + math.sin(ang) * ln),
                                         segs=8, jitter=ln * 0.2),
                              random.uniform(0.12, 0.28)))
        self.flashes.append((x, y, 0.14))
        self.particles.burst(x, y, int(22 * self.density), speed * 1.2,
                             life=0.45, size=4, color=NARUTO_CORE,
                             drag=0.9, grow=-2.0)

    def draw(self, overlay):
        if not self.active:
            return
        cx, cy = int(self.pos[0]), int(self.pos[1])
        intensity = self.intensity

        # Main bolts + forks (bright cyan core, darker blue edge).
        for pts, ttl in self.arcs:
            arr = np.array(pts, dtype=np.int32).reshape(-1, 1, 2)
            alpha = int(255 * min(1.0, ttl * 5.5))
            cv2.polylines(overlay, [arr], False,
                          (*NARUTO_CYAN, alpha),
                          max(1, int(3 * intensity)), cv2.LINE_AA)
            cv2.polylines(overlay, [arr], False,
                          (255, 255, 255, max(1, alpha // 3)),
                          1, cv2.LINE_AA)

        # Electric core at the hand.
        core_r = max(3, int(8 * intensity * (0.8 + 0.4 * math.sin(self.t * 12))))
        cv2.circle(overlay, (cx, cy), core_r, (*NARUTO_CORE, 230), -1, cv2.LINE_AA)
        cv2.circle(overlay, (cx, cy), max(1, core_r // 2),
                   (*NARUTO_WHITE, 240), -1, cv2.LINE_AA)
        # outer chidori aura
        cv2.circle(overlay, (cx, cy), int(core_r * 1.8), (*NARUTO_CYAN, 70), -1, cv2.LINE_AA)

        # Rapid flashes on bursts.
        for x, y, ttl in self.flashes:
            r = int(55 * intensity * (1.3 - ttl * 4))
            cv2.circle(overlay, (int(x), int(y)), max(4, r),
                       (*NARUTO_CORE, int(200 * ttl * 7)), -1, cv2.LINE_AA)
