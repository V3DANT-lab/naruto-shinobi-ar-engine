"""MediaPipe hand tracking + hand-sign (gesture) recognition.

Wraps mp.solutions.hands and produces a small list of HandState objects each
frame. All coordinates are pixel positions in the (possibly resized) frame.

HandState.fingers is a 5-tuple (thumb, index, middle, ring, pinky) of 0/1.
A GestureRecognizer matches those patterns against configurable hand signs
and fires technique toggles after a hold time.
"""

from __future__ import annotations

import math
from collections import deque
from dataclasses import dataclass, field

import cv2
import mediapipe as mp
import numpy as np

from .config import (
    MAX_TRAIL_POINTS, SMOOTH_ALPHA, VELOCITY_ALPHA,
    HAND_SIGNS, SIGN_HOLD, TOGGLE_COOLDOWN, TECHNIQUE_NAMES,
)

# MediaPipe hand landmark indices
WRIST = 0
INDEX_TIP = 8
MIDDLE_TIP = 12
RING_TIP = 16
PINKY_TIP = 20
THUMB_TIP = 4
THUMB_IP = 3
# (tip, pip) pairs used for extended-finger detection (four fingers)
FINGER_PAIRS = [
    (INDEX_TIP, 6),
    (MIDDLE_TIP, 10),
    (RING_TIP, 14),
    (PINKY_TIP, 18),
]


def _ema(old: float, new: float, alpha: float) -> float:
    return old + (new - old) * alpha


@dataclass
class HandState:
    """Per-hand tracked state for one frame."""

    wrist: tuple[float, float] = (0.0, 0.0)
    prev_wrist: tuple[float, float] = (0.0, 0.0)
    velocity: tuple[float, float] = (0.0, 0.0)   # smoothed px/frame
    speed: float = 0.0                            # smoothed px/frame magnitude
    palm_angle: float = 0.0                       # degrees
    fingers: tuple[int, ...] = (0, 0, 0, 0, 0)    # (thumb,index,middle,ring,pinky)
    extended_count: int = 0                       # 0=fist .. 5=open palm
    landmarks: list = field(default_factory=list)  # raw pixel landmarks
    handedness: str = "Right"
    palm_center: tuple[float, float] = (0.0, 0.0)  # centre of the palm
    # smoothed history of recent wrist positions (oldest -> newest)
    history: deque = field(default_factory=lambda: deque(maxlen=MAX_TRAIL_POINTS))

    @property
    def is_open_palm(self) -> bool:
        return self.extended_count >= 4

    @property
    def is_fist(self) -> bool:
        return self.extended_count <= 1


class HandTracker:
    """Runs MediaPipe Hands and maintains smoothed per-hand state."""

    def __init__(self, max_hands: int = 2, min_detection_confidence: float = 0.6,
                 min_tracking_confidence: float = 0.6):
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=max_hands,
            min_detection_confidence=min_detection_confidence,
            min_tracking_confidence=min_tracking_confidence,
        )
        self._states: list[HandState] = []

    def process(self, frame_bgr: np.ndarray) -> list[HandState]:
        """Process a BGR frame, return tracked hands (pixel coords)."""
        rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        rgb.flags.writeable = False
        results = self.hands.process(rgb)

        h, w = frame_bgr.shape[:2]
        new_states: list[HandState] = []

        if results.multi_hand_landmarks:
            handedness = (
                [h.label for h in results.multi_handedness]
                if results.multi_handedness else ["Right"] * len(results.multi_hand_landmarks)
            )
            for i, lm_list in enumerate(results.multi_hand_landmarks):
                lm = lm_list.landmark
                pts = np.array([(p.x * w, p.y * h) for p in lm], dtype=np.float32)

                wrist_raw = pts[WRIST]
                state = self._match_state(wrist_raw)

                # EMA smoothing of wrist position
                if state.history:
                    swx, swy = state.history[-1]
                    wx = _ema(swx, float(wrist_raw[0]), SMOOTH_ALPHA)
                    wy = _ema(swy, float(wrist_raw[1]), SMOOTH_ALPHA)
                else:
                    wx, wy = float(wrist_raw[0]), float(wrist_raw[1])

                state.prev_wrist = state.wrist
                state.wrist = (wx, wy)

                # Instantaneous velocity then EMA
                dx = wx - (state.prev_wrist[0] if state.prev_wrist != (0.0, 0.0) else wx)
                dy = wy - (state.prev_wrist[1] if state.prev_wrist != (0.0, 0.0) else wy)
                state.velocity = (
                    _ema(state.velocity[0], dx, VELOCITY_ALPHA),
                    _ema(state.velocity[1], dy, VELOCITY_ALPHA),
                )
                inst_speed = float(np.hypot(dx, dy))
                state.speed = _ema(state.speed, inst_speed, VELOCITY_ALPHA)

                # Palm orientation: angle of wrist -> middle-finger MCP vector
                mx, my = pts[9]
                state.palm_angle = math.degrees(math.atan2(my - wy, mx - wx))

                # Finger pattern + palm centre
                state.fingers = self._count_fingers(pts)
                state.extended_count = sum(state.fingers)
                # Palm centre: average of the five MCP joints
                mcps = pts[[1, 5, 9, 13, 17]]
                state.palm_center = (float(mcps[:, 0].mean()), float(mcps[:, 1].mean()))

                state.landmarks = [tuple(p) for p in pts]
                state.handedness = handedness[i] if i < len(handedness) else "Right"
                state.history.append((wx, wy))
                new_states.append(state)

        self._states = new_states
        return new_states

    def _match_state(self, wrist_raw: tuple[float, float]) -> HandState:
        """Find the closest previous state to continue its history."""
        best, best_d = None, float("inf")
        for s in self._states:
            d = (s.wrist[0] - wrist_raw[0]) ** 2 + (s.wrist[1] - wrist_raw[1]) ** 2
            if d < best_d:
                best, best_d = s, d
        if best is not None and best_d < 120.0 ** 2:
            return best
        return HandState()

    @staticmethod
    def _count_fingers(pts: np.ndarray) -> tuple[int, ...]:
        """Return (thumb, index, middle, ring, pinky) extended flags."""
        flags = []
        for tip, pip in FINGER_PAIRS:
            # finger extended if tip is above its PIP joint (image y grows down)
            flags.append(1 if pts[tip][1] < pts[pip][1] - 4.0 else 0)
        # thumb: extended if tip is farther from wrist than the IP joint
        thumb_ext = 1 if np.linalg.norm(pts[THUMB_TIP] - pts[WRIST]) > \
                          np.linalg.norm(pts[THUMB_IP] - pts[WRIST]) else 0
        return (thumb_ext, *flags)

    def close(self) -> None:
        try:
            self.hands.close()
        except Exception:
            pass


class GestureRecognizer:
    """Detects configurable hand signs and toggles techniques.

    A sign must be held continuously (across frames/hands) for SIGN_HOLD
    seconds before it toggles the matching technique on/off. A cooldown
    prevents rapid flicker.
    """

    def __init__(self):
        # map technique id -> (display name, expected pattern)
        self._signs = {tid: (name, tuple(pat)) for tid, name, pat in HAND_SIGNS}
        self._current: str | None = None   # technique id currently being held
        self._start = 0.0
        self._last_toggle = 0.0
        self.active_technique: str | None = None  # currently active technique id

    def _matching_technique(self, fingers: tuple[int, ...]) -> str | None:
        for tid, (_name, pattern) in self._signs.items():
            if fingers == pattern:
                return tid
        return None

    def update(self, hands: list[HandState], now: float) -> str | None:
        """Call once per frame. Returns the technique id that just toggled,
        or None."""
        triggered = None

        # Which sign is being held right now (any hand matching)
        held = None
        for hand in hands:
            tid = self._matching_technique(hand.fingers)
            if tid is not None:
                held = tid
                break

        if held is not None:
            if self._current != held:
                # new sign started being held
                self._current = held
                self._start = now
            else:
                # same sign held continuously — check hold threshold
                hold_needed = SIGN_HOLD.get(held, 0.6)
                if (now - self._start) >= hold_needed and \
                   (now - self._last_toggle) >= TOGGLE_COOLDOWN:
                    # toggle
                    if self.active_technique == held:
                        self.active_technique = None  # deactivate
                    else:
                        self.active_technique = held  # activate
                    triggered = self.active_technique if self.active_technique else held
                    self._last_toggle = now
                    # reset so the same held sign won't re-trigger immediately
                    self._current = None
        else:
            self._current = None

        return triggered

    def clear(self) -> None:
        self._current = None
        self.active_technique = None

    @property
    def held_sign(self) -> str | None:
        """Display name of the sign currently being held, if any."""
        if self._current is None:
            return None
        return TECHNIQUE_NAMES.get(self._current, self._current)


class SyntheticHand:
    """Demo mode: a fake hand that cycles through hand signs so every
    technique can be exercised without a webcam."""

    def __init__(self, w: int, h: int):
        self.w, self.h = w, h
        self.t = 0.0
        self._state = HandState()
        self._state.wrist = (w * 0.5, h * 0.45)
        self._state.prev_wrist = self._state.wrist
        self._state.history.append(self._state.wrist)
        self._sign_order = [tid for tid, _n, _p in HAND_SIGNS]
        self._sign_idx = 0
        self._sign_since = 0.0

    def process(self, frame: np.ndarray) -> list[HandState]:
        self.t += 0.035
        cx = self.w * 0.5 + self.w * 0.30 * np.sin(self.t)
        cy = self.h * 0.45 + self.h * 0.25 * np.sin(self.t * 1.5)

        # cycle through signs every ~4 seconds so demo covers all techniques
        self._sign_since += 0.035
        if self._sign_since > 4.0:
            self._sign_since = 0.0
            self._sign_idx = (self._sign_idx + 1) % len(self._sign_order)

        fingers = self._current_sign_pattern()
        st = self._state
        st.prev_wrist = st.wrist
        wx = _ema(st.wrist[0], float(cx), SMOOTH_ALPHA)
        wy = _ema(st.wrist[1], float(cy), SMOOTH_ALPHA)
        st.wrist = (wx, wy)
        dx, dy = wx - st.prev_wrist[0], wy - st.prev_wrist[1]
        st.velocity = (_ema(st.velocity[0], dx, VELOCITY_ALPHA),
                       _ema(st.velocity[1], dy, VELOCITY_ALPHA))
        st.speed = _ema(st.speed, float(np.hypot(dx, dy)), VELOCITY_ALPHA)
        st.palm_angle = float(np.degrees(self.t))
        st.fingers = fingers
        st.extended_count = sum(fingers)
        st.palm_center = (wx, wy - 15)
        st.handedness = "Right"
        st.landmarks = [(wx, wy)] * 21
        st.history.append(st.wrist)
        return [st]

    def _current_sign_pattern(self) -> tuple[int, ...]:
        tid = self._sign_order[self._sign_idx]
        for t_id, _name, pat in HAND_SIGNS:
            if t_id == tid:
                return pat
        return (0, 0, 0, 0, 0)
