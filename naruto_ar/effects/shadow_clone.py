"""Shadow Clone — webcam frame buffering with translucent copies.

Features:
- Buffers recent webcam frames and replays them as multiple translucent
  copies of the user's movement (ghostly after-images).
- Blue-white energy outlines around the user silhouette.
- Smooth alpha decay from the newest to the oldest clone.
"""

from __future__ import annotations

from collections import deque

import cv2
import numpy as np

from ..config import (
    NARUTO_OUTLINE, SHADOW_CLONE_ALPHA_START, SHADOW_CLONE_ALPHA_STEP,
    SHADOW_CLONE_FRAMES,
)
from .base import Effect


class ShadowCloneEffect(Effect):
    name = "Shadow Clone"

    def __init__(self, particles, intensity=1.0, density=1.0):
        super().__init__(particles, intensity, density)
        self.active = False
        self._buffer: deque = deque(maxlen=SHADOW_CLONE_FRAMES)

    def buffer_frame(self, frame_bgr: np.ndarray) -> None:
        """Call every frame with the latest camera frame so clones trail it."""
        self._buffer.append(frame_bgr.copy())

    def update(self, hands, dt, frame_shape):
        super().update(hands, dt, frame_shape)
        # no particle spawning by default; clones are pure frame echoes

    def draw(self, overlay: np.ndarray) -> None:
        if not self.active or len(self._buffer) < 2:
            return
        h, w = overlay.shape[:2]
        intensity = self.intensity

        frames = list(self._buffer)
        # newest frame is kept for the energy outline; older frames become clones
        clones = frames[:-1]
        if not clones:
            return

        ov = overlay.astype(np.float32)
        n = len(clones)
        for i, f in enumerate(clones):
            # oldest = most transparent
            alpha = (SHADOW_CLONE_ALPHA_START -
                     i * SHADOW_CLONE_ALPHA_STEP) * intensity
            alpha = max(0.0, min(0.9, alpha))
            if alpha <= 0:
                continue
            # match size (buffer stores full-res frames)
            if f.shape[:2] != (h, w):
                f = cv2.resize(f, (w, h))
            f32 = f.astype(np.float32)
            # blend only where the user is present (non-dark pixels) so the
            # background doesn't muddy the clones
            mask = f32.mean(axis=2) > 18
            if not mask.any():
                continue
            ov[:, :, :3] = np.where(mask[..., None],
                                    ov[:, :, :3] * (1.0 - alpha) + f32 * alpha,
                                    ov[:, :, :3])
            ov[:, :, 3] = np.maximum(ov[:, :, 3],
                                     mask.astype(np.float32) * 255 * alpha)
        overlay[:, :, :] = np.clip(ov, 0, 255).astype(np.uint8)

        # Blue-white energy outline around the latest silhouette.
        self._draw_energy_outline(overlay, frames[-1], intensity)

    def _draw_energy_outline(self, overlay, frame_bgr, intensity):
        h, w = overlay.shape[:2]
        f = frame_bgr
        if f.shape[:2] != (h, w):
            f = cv2.resize(f, (w, h))
        gray = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        gray = cv2.GaussianBlur(gray, (5, 5), 0)
        edges = cv2.Canny(gray, 40, 110)
        edges = cv2.dilate(edges, np.ones((3, 3), np.uint8), iterations=1)
        # build blue-white outline layer
        alpha = int(150 * intensity)
        if alpha <= 0:
            return
        ov = overlay.astype(np.float32)
        mask = edges > 0
        b, g, r = NARUTO_OUTLINE
        ov[:, :, 0] = np.where(mask, np.minimum(255, ov[:, :, 0] * 0.5 + b), ov[:, :, 0])
        ov[:, :, 1] = np.where(mask, np.minimum(255, ov[:, :, 1] * 0.5 + g), ov[:, :, 1])
        ov[:, :, 2] = np.where(mask, np.minimum(255, ov[:, :, 2] * 0.5 + r), ov[:, :, 2])
        ov[:, :, 3] = np.maximum(ov[:, :, 3], mask.astype(np.float32) * alpha)
        overlay[:, :, :] = np.clip(ov, 0, 255).astype(np.uint8)
