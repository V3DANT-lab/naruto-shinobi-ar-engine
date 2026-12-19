"""CPU-light particle system shared by all Naruto techniques.

Particles are plain objects with physics (drag, gravity, growth) and are
capped so the engine stays usable on low-end hardware. Rendering uses
single cv2.circle calls on the RGBA overlay with additive-style bright fade.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass

import cv2
import numpy as np

from .config import PARTICLE_CAP


@dataclass
class Particle:
    x: float
    y: float
    vx: float
    vy: float
    life: float          # seconds remaining
    max_life: float
    size: float
    color: tuple         # BGR
    gravity: float = 0.0
    drag: float = 0.98
    grow: float = 0.0     # size change per second
    additive: bool = True


class ParticleSystem:
    def __init__(self, cap: int = PARTICLE_CAP):
        self.cap = cap
        self.particles: list[Particle] = []

    def spawn(self, x, y, vx, vy, life, size, color,
              gravity=0.0, drag=0.98, grow=0.0, additive=True) -> None:
        if len(self.particles) >= self.cap:
            # drop oldest to stay within budget
            self.particles.pop(0)
        self.particles.append(Particle(
            x=float(x), y=float(y), vx=float(vx), vy=float(vy),
            life=float(life), max_life=float(life), size=float(size),
            color=color, gravity=gravity, drag=drag, grow=grow,
            additive=additive,
        ))

    def burst(self, x, y, count, speed, life, size, color,
              spread=math.pi * 2, gravity=0.0, drag=0.94, grow=0.0,
              direction=None) -> None:
        for _ in range(count):
            ang = random.uniform(-spread / 2, spread / 2)
            if direction is not None:
                base = math.atan2(direction[1], direction[0])
                ang = base + ang
            sp = random.uniform(speed * 0.3, speed)
            self.spawn(
                x, y,
                vx=math.cos(ang) * sp,
                vy=math.sin(ang) * sp - speed * 0.15,
                life=random.uniform(life * 0.5, life),
                size=random.uniform(size * 0.5, size * 1.4),
                color=color,
                gravity=gravity, drag=drag, grow=grow,
            )

    def update(self, dt: float) -> None:
        keep = []
        for p in self.particles:
            p.life -= dt
            if p.life <= 0:
                continue
            p.vy += p.gravity * dt * 60.0
            p.vx *= p.drag
            p.vy *= p.drag
            p.x += p.vx * dt * 60.0
            p.y += p.vy * dt * 60.0
            p.size = max(0.4, p.size + p.grow * dt)
            keep.append(p)
        self.particles = keep

    def draw(self, overlay: np.ndarray, intensity: float = 1.0) -> None:
        for p in self.particles:
            t = p.life / p.max_life  # 1 -> 0
            alpha = int(255 * min(1.0, t * 1.7))
            if alpha <= 8:
                continue
            r = max(1, int(p.size * (0.5 + 0.5 * t) * intensity))
            b, g, rcol = p.color
            fade = int(70 * (1 - t))
            col = (min(255, b + fade), min(255, g + fade), min(255, rcol + fade))
            cv2.circle(overlay, (int(p.x), int(p.y)), r, (*col, alpha), -1, cv2.LINE_AA)

    def clear(self) -> None:
        self.particles.clear()
