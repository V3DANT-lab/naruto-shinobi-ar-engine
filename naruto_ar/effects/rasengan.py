"""Rasengan — rotating blue chakra sphere above the palm.

Features:
- Smooth-follows the user's palm (centre sits slightly above it).
- Multiple rotating particle layers (rings) at different radii/speeds.
- Swirling energy ribbons wrapped around the sphere.
- Bright white-blue pulsating core.
- Layered additive glow for a volumetric, live-action look.
"""

from __future__ import annotations

import math
import random

import cv2
import numpy as np

from ..config import (
    NARUTO_BLUE, NARUTO_CYAN, NARUTO_CORE, NARUTO_WHITE,
    RASENGAN_BASE_RADIUS, RASENGAN_FOLLOW_ALPHA, RASENGAN_HEIGHT_OFFSET,
    RASENGAN_LAYERS, RASENGAN_PARTICLES_PER_LAYER, RASENGAN_RIBBONS,
    RASENGAN_ROT_SPEED,
)
from .base import Effect


class RasenganEffect(Effect):
    name = "Rasengan"

    def __init__(self, particles, intensity=1.0, density=1.0):
        super().__init__(particles, intensity, density)
        self.active = False
        self.pos = np.array([0.0, 0.0], dtype=np.float32)
        self.target = np.array([0.0, 0.0], dtype=np.float32)
        self.layer_angles = [0.0] * RASENGAN_LAYERS
        self.ribbon_angles = [0.0] * RASENGAN_RIBBONS

    def update(self, hands, dt, frame_shape):
        super().update(hands, dt, frame_shape)
        if not self.active:
            return
        h, w = frame_shape

        # Target: palm centre of the first tracked hand, lifted above the palm.
        if hands:
            self.target = np.array(hands[0].palm_center, dtype=np.float32)
            self.target[1] += RASENGAN_HEIGHT_OFFSET
        # Smooth follow so the sphere sticks to the palm.
        self.pos += (self.target - self.pos) * RASENGAN_FOLLOW_ALPHA
        self.pos[0] = float(np.clip(self.pos[0], 40, w - 40))
        self.pos[1] = float(np.clip(self.pos[1], 40, h - 40))

        # Rotate each particle layer at a different speed/direction.
        for i in range(RASENGAN_LAYERS):
            self.layer_angles[i] += RASENGAN_ROT_SPEED * dt * (
                1.0 + i * 0.45) * (1.0 if i % 2 == 0 else -1.0)
        for i in range(RASENGAN_RIBBONS):
            self.ribbon_angles[i] += RASENGAN_ROT_SPEED * dt * 0.55 * (1.0 + i * 0.3)

        # Spawn particles in rotating rings (swirling chakra layers).
        density = max(0.2, self.density)
        for i in range(RASENGAN_LAYERS):
            radius = RASENGAN_BASE_RADIUS * (0.5 + 0.5 * (i / max(1, RASENGAN_LAYERS - 1)))
            ang = self.layer_angles[i]
            count = max(2, int(RASENGAN_PARTICLES_PER_LAYER * density *
                               (0.6 + 0.8 * (i / max(1, RASENGAN_LAYERS - 1)))))
            for k in range(count):
                a = ang + (k / count) * math.pi * 2
                px = float(self.pos[0] + math.cos(a) * radius)
                py = float(self.pos[1] + math.sin(a) * radius)
                # tangential velocity -> particles swirl around the sphere
                sp = RASENGAN_ROT_SPEED * radius * 0.55
                self.particles.spawn(
                    px, py,
                    vx=-math.sin(a) * sp, vy=math.cos(a) * sp,
                    life=random.uniform(0.12, 0.30),
                    size=random.uniform(1.5, 3.0) * self.intensity,
                    color=NARUTO_BLUE if i % 2 == 0 else NARUTO_CYAN,
                    drag=0.88, grow=-2.5,
                )
        # Bright core sparkles.
        if random.random() < 0.28 * density:
            self.particles.spawn(
                float(self.pos[0] + random.uniform(-8, 8)),
                float(self.pos[1] + random.uniform(-8, 8)),
                vx=random.uniform(-3, 3), vy=random.uniform(-3, 3),
                life=random.uniform(0.18, 0.45),
                size=random.uniform(2.0, 4.5) * self.intensity,
                color=NARUTO_CORE, drag=0.94, grow=-3.0,
            )

    def draw(self, overlay):
        if not self.active:
            return
        cx, cy = int(self.pos[0]), int(self.pos[1])
        intensity = self.intensity
        base_r = int(RASENGAN_BASE_RADIUS * intensity)

        # Outer volumetric chakra sphere (concentric soft glows).
        for s in range(5, 0, -1):
            r = max(1, int(base_r * (0.25 + 0.75 * (s / 5))))
            a = int(85 * (s / 5) * intensity)
            cv2.circle(overlay, (cx, cy), r, (*NARUTO_BLUE, a), -1, cv2.LINE_AA)

        # Mid sphere rim highlights.
        self._draw_ring(overlay, (cx, cy), int(base_r * 1.0), NARUTO_CYAN,
                        alpha=int(170 * intensity), thickness=2)
        self._draw_ring(overlay, (cx, cy), int(base_r * 0.62), NARUTO_BLUE,
                        alpha=int(130 * intensity), thickness=2)

        # Swirling energy ribbons wrapped around the sphere.
        for i in range(RASENGAN_RIBBONS):
            ang = self.ribbon_angles[i]
            r = base_r * (0.65 + 0.7 * (i / max(1, RASENGAN_RIBBONS - 1)))
            axes = (int(r), max(2, int(r * 0.5)))
            thick = max(2, int(6 * intensity * (0.55 + 0.45 * (i / max(1, RASENGAN_RIBBONS - 1)))))
            # two interleaved ribbon arcs on opposite sides
            cv2.ellipse(overlay, (cx, cy), axes, math.degrees(ang), 0, 105,
                        (*NARUTO_CYAN, int(140 * intensity)), thick, cv2.LINE_AA)
            cv2.ellipse(overlay, (cx, cy), axes, math.degrees(ang + math.pi), 0, 105,
                        (*NARUTO_BLUE, int(100 * intensity)), thick, cv2.LINE_AA)

        # Bright white-blue pulsating core.
        pulse = 0.72 + 0.28 * math.sin(self.t * 9.0)
        core_r = max(2, int(13 * intensity * pulse))
        self._draw_glow_circle(overlay, (cx, cy), core_r, NARUTO_CORE,
                               alpha=240, soft_steps=3)
        cv2.circle(overlay, (cx, cy), max(1, core_r // 2),
                   (*NARUTO_WHITE, 255), -1, cv2.LINE_AA)

    # ---- small local helpers (kept here to avoid coupling to base) ----
    @staticmethod
    def _draw_glow_circle(overlay, center, radius, color_bgr, alpha, soft_steps):
        cx, cy = int(center[0]), int(center[1])
        for s in range(soft_steps, 0, -1):
            r = max(1, int(radius * (0.3 + 0.7 * (s / soft_steps))))
            a = int(alpha * (0.2 + 0.15 * (s / soft_steps)))
            cv2.circle(overlay, (cx, cy), r, (*color_bgr, a), -1, cv2.LINE_AA)

    @staticmethod
    def _draw_ring(overlay, center, radius, color_bgr, alpha, thickness):
        cv2.ellipse(overlay, (int(center[0]), int(center[1])),
                    (int(radius), int(radius)), 0, 0, 360,
                    (*color_bgr, alpha), thickness, cv2.LINE_AA)
