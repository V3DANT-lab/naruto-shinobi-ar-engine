"""Rasenshuriken — rotating multi-bladed energy projectile.

Features:
- Rotating multi-bladed energy structure (shuriken) at the palm.
- Circular motion trails around the spinning blades.
- Spinning projectile that launches on a fast forward thrust (release).
- Dramatic release animation with a trailing wake.
"""

from __future__ import annotations

import math
import random

import cv2
import numpy as np

from ..config import (
    NARUTO_CORE, NARUTO_CYAN, NARUTO_PURPLE, NARUTO_WHITE,
    RASENSHIKEN_BLADES, RASENSHIKEN_BLADE_LENGTH, RASENSHIKEN_ROT_SPEED,
    RASENSHIKEN_TRAIL_RINGS, RASENSHIKEN_RELEASE_SPEED, RASENSHIKEN_FOLLOW_ALPHA,
)
from .base import Effect


class RasenshurikenEffect(Effect):
    name = "Rasenshuriken"

    def __init__(self, particles, intensity=1.0, density=1.0):
        super().__init__(particles, intensity, density)
        self.active = False
        self.released = False
        self.pos = np.array([0.0, 0.0], dtype=np.float32)
        self.target = np.array([0.0, 0.0], dtype=np.float32)
        self.blade_angle = 0.0
        self.proj_pos = None          # np.array [x,y] once released
        self.proj_vel = np.array([0.0, 0.0])
        self.proj_angle = 0.0
        self.trail: list[tuple[float, float]] = []
        self._cooldown = 0.0
        self._release_flash_ttl = 0.0

    def update(self, hands, dt, frame_shape):
        super().update(hands, dt, frame_shape)
        if not self.active:
            return
        h, w = frame_shape

        if hands:
            self.target = np.array(hands[0].wrist, dtype=np.float32)
            speed = hands[0].speed
            palm_angle = math.radians(hands[0].palm_angle)
        else:
            speed = 0.0
            palm_angle = 0.0

        self._cooldown = max(0.0, self._cooldown - dt)
        if self._release_flash_ttl > 0:
            self._release_flash_ttl -= dt

        if not self.released:
            # Spin the shuriken at the palm.
            self.pos += (self.target - self.pos) * RASENSHIKEN_FOLLOW_ALPHA
            self.pos[0] = float(np.clip(self.pos[0], 30, w - 30))
            self.pos[1] = float(np.clip(self.pos[1], 30, h - 30))
            self.blade_angle += RASENSHIKEN_ROT_SPEED * dt

            # Circular motion-trail particle rings around the blades.
            density = max(0.2, self.density)
            for i in range(RASENSHIKEN_TRAIL_RINGS):
                radius = RASENSHIKEN_BLADE_LENGTH * (
                    0.45 + 0.55 * (i / max(1, RASENSHIKEN_TRAIL_RINGS - 1)))
                base = self.blade_angle + i * (math.pi * 0.6)
                count = max(4, int(10 * density * (0.7 + 0.6 * i)))
                for k in range(count):
                    a = base + (k / count) * math.pi * 2
                    px = float(self.pos[0] + math.cos(a) * radius)
                    py = float(self.pos[1] + math.sin(a) * radius)
                    sp = RASENSHIKEN_ROT_SPEED * radius * 0.5
                    self.particles.spawn(
                        px, py,
                        vx=-math.sin(a) * sp, vy=math.cos(a) * sp,
                        life=random.uniform(0.10, 0.22),
                        size=random.uniform(1.2, 2.6) * self.intensity,
                        color=NARUTO_PURPLE if i % 2 == 0 else NARUTO_CORE,
                        drag=0.85, grow=-2.0,
                    )

            # Release on a fast forward thrust (throw gesture).
            if speed > 42.0 and self._cooldown <= 0:
                self._release(palm_angle)
                self._cooldown = 0.45
        else:
            # Projectile in flight: spin fast and leave a burning wake.
            self.proj_pos = self.proj_pos + self.proj_vel * dt
            self.proj_angle += RASENSHIKEN_ROT_SPEED * dt * 3.5
            self.trail.append((float(self.proj_pos[0]), float(self.proj_pos[1])))
            if len(self.trail) > 44:
                self.trail.pop(0)
            # wake particles
            for _ in range(int(5 * density)):
                back = self.trail[-1] if self.trail else self.proj_pos
                ang = math.atan2(self.proj_vel[1], self.proj_vel[0]) + math.pi
                jit = random.uniform(-0.5, 0.5)
                px = float(back[0] + math.cos(ang + jit) * random.uniform(2, 14))
                py = float(back[1] + math.sin(ang + jit) * random.uniform(2, 14))
                self.particles.spawn(
                    px, py,
                    vx=self.proj_vel[0] * 0.25 + random.uniform(-4, 4),
                    vy=self.proj_vel[1] * 0.25 + random.uniform(-4, 4),
                    life=random.uniform(0.15, 0.30),
                    size=random.uniform(2.0, 4.0) * self.intensity,
                    color=NARUTO_CORE, drag=0.9, grow=-2.5,
                )
            # expire when off-screen
            px, py = self.proj_pos
            if px < -60 or px > w + 60 or py < -60 or py > h + 60:
                self.released = False
                self.proj_pos = None
                self.trail = []

    def _release(self, palm_angle_rad: float) -> None:
        self.released = True
        self.proj_pos = self.pos.copy()
        self.proj_vel = np.array([math.cos(palm_angle_rad),
                                  math.sin(palm_angle_rad)],
                                 dtype=np.float32) * RASENSHIKEN_RELEASE_SPEED
        self.proj_angle = self.blade_angle
        self.trail = [(float(self.pos[0]), float(self.pos[1]))]
        self._release_flash_ttl = 0.25

    def draw(self, overlay):
        if not self.active:
            return
        intensity = self.intensity

        if not self.released:
            cx, cy = int(self.pos[0]), int(self.pos[1])
            blen = RASENSHIKEN_BLADE_LENGTH * intensity
            bwidth = max(3, int(9 * intensity))

            # Multi-bladed energy structure.
            for i in range(RASENSHIKEN_BLADES):
                a = self.blade_angle + i * (math.pi * 2 / RASENSHIKEN_BLADES)
                tip = (float(self.pos[0] + math.cos(a) * blen),
                       float(self.pos[1] + math.sin(a) * blen))
                cx2, cy2 = int(tip[0]), int(tip[1])
                mid = ((cx + cx2) // 2, (cy + cy2) // 2)
                # blade body (elongated ellipse)
                axes = (int(blen * 0.52), bwidth)
                cv2.ellipse(overlay, mid, axes, math.degrees(a), 0, 360,
                            (*NARUTO_PURPLE, int(150 * intensity)), -1, cv2.LINE_AA)
                cv2.ellipse(overlay, mid, axes, math.degrees(a), 0, 360,
                            (*NARUTO_CORE, int(90 * intensity)), max(1, bwidth // 3), cv2.LINE_AA)

            # Circular motion-trail rings around the shuriken.
            for i in range(RASENSHIKEN_TRAIL_RINGS):
                radius = blen * (0.5 + 0.5 * (i / max(1, RASENSHIKEN_TRAIL_RINGS - 1)))
                phase = self.blade_angle + i * 0.8
                sweep = 1.9
                cv2.ellipse(overlay, (cx, cy), (int(radius), int(radius)),
                            math.degrees(phase), 0, math.degrees(sweep),
                            (*NARUTO_CYAN, int(130 * intensity)), 2, cv2.LINE_AA)

            # Core.
            core_r = max(2, int(10 * intensity * (0.75 + 0.25 * math.sin(self.t * 10))))
            cv2.circle(overlay, (cx, cy), core_r, (*NARUTO_CORE, 230), -1, cv2.LINE_AA)
            cv2.circle(overlay, (cx, cy), max(1, core_r // 2), (*NARUTO_WHITE, 245), -1, cv2.LINE_AA)
        else:
            px, py = int(self.proj_pos[0]), int(self.proj_pos[1])
            # Release flash at launch point fades quickly.
            if self._release_flash_ttl > 0:
                r = int(70 * intensity * (1.0 - self._release_flash_ttl / 0.25))
                cv2.circle(overlay, (px, py), max(4, r),
                           (*NARUTO_WHITE, int(200 * self._release_flash_ttl / 0.25)),
                           -1, cv2.LINE_AA)

            # Projectile wake trail.
            if len(self.trail) > 1:
                pts = np.array(self.trail, dtype=np.int32).reshape(-1, 1, 2)
                for j in range(len(pts) - 1):
                    t = j / max(1, len(pts) - 1)
                    a = int(200 * t * intensity)
                    cv2.line(overlay, tuple(pts[j][0]), tuple(pts[j + 1][0]),
                             (*NARUTO_CORE, a), max(2, int(4 * intensity * t)), cv2.LINE_AA)

            # Spinning projectile blade (small shuriken at tip).
            b2 = RASENSHIKEN_BLADE_LENGTH * 0.5 * intensity
            for i in range(4):
                a = self.proj_angle + i * (math.pi / 2)
                tip = (float(px + math.cos(a) * b2), float(py + math.sin(a) * b2))
                mid = ((px + int(tip[0])) // 2, (py + int(tip[1])) // 2)
                axes = (int(b2 * 0.5), max(2, int(5 * intensity)))
                cv2.ellipse(overlay, mid, axes, math.degrees(a), 0, 360,
                            (*NARUTO_PURPLE, 180), -1, cv2.LINE_AA)

            cv2.circle(overlay, (px, py), max(2, int(8 * intensity)),
                       (*NARUTO_CORE, 235), -1, cv2.LINE_AA)
            cv2.circle(overlay, (px, py), max(1, int(4 * intensity)),
                       (*NARUTO_WHITE, 250), -1, cv2.LINE_AA)
