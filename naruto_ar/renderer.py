"""Frame compositor for the Naruto engine.

RGBA effect overlay -> camera frame with alpha blending, additive bloom and a
light motion-blur trail buffer. All CPU-side OpenCV.
"""

from __future__ import annotations

import cv2
import numpy as np


class Renderer:
    def __init__(self, width: int, height: int,
                 bloom_strength: float = 0.65,
                 motion_blur: float = 0.30):
        self.w, self.h = width, height
        self.bloom_strength = bloom_strength
        self.motion_blur = motion_blur
        self._prev_frame: np.ndarray | None = None
        # pre-allocate overlay to avoid per-frame allocs
        self.overlay = np.zeros((height, width, 4), dtype=np.uint8)

    def reset_overlay(self) -> None:
        self.overlay.fill(0)

    def composite(self, frame: np.ndarray) -> np.ndarray:
        """Blend overlay onto frame and apply bloom + light motion blur."""
        ov = self.overlay
        alpha = ov[:, :, 3:4].astype(np.float32) / 255.0
        rgb = ov[:, :, :3].astype(np.float32)

        f = frame.astype(np.float32)
        # alpha composite
        out = f * (1.0 - alpha) + rgb * alpha

        # bloom: blurred additive glow (single Gaussian, cheap)
        glow_src = (rgb * alpha).astype(np.uint8)
        blur = cv2.GaussianBlur(glow_src, (0, 0), sigmaX=10, sigmaY=10)
        out += blur.astype(np.float32) * self.bloom_strength

        out = np.clip(out, 0, 255).astype(np.uint8)

        # subtle motion blur against previous output (smears fast movement)
        if self._prev_frame is not None and self.motion_blur > 0:
            out = cv2.addWeighted(
                out, 1.0 - self.motion_blur * 0.5,
                self._prev_frame, self.motion_blur * 0.5, 0)
        self._prev_frame = out.copy()
        return out
