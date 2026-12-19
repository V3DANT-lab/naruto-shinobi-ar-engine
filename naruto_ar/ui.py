"""Dark anime-inspired HUD for the Naruto Shinobi AR Engine (OpenCV only)."""

from __future__ import annotations

import cv2

from .config import TECHNIQUE_NAMES

PANEL = (24, 22, 30)
PANEL_EDGE = (90, 60, 110)
TEXT = (220, 215, 230)
TEXT_DIM = (140, 135, 160)
ACCENT = (255, 140, 30)
ACCENT2 = (255, 255, 60)
REC = (60, 60, 230)


def _text(img, s, pos, scale=0.5, color=TEXT, thickness=1):
    cv2.putText(img, s, pos, cv2.FONT_HERSHEY_SIMPLEX, scale, color,
                thickness, cv2.LINE_AA)


def draw_hud(frame, fps, technique, technique_idx, hands_detected,
             intensity, density, recording, show_help, sign_hint=None,
             active=None):
    h, w = frame.shape[:2]
    cv2.rectangle(frame, (0, 0), (w, 46), PANEL, -1)
    cv2.line(frame, (0, 46), (w, 46), PANEL_EDGE, 1)
    _text(frame, "SHINOBI AR ENGINE", (14, 20), 0.55, ACCENT, 2)
    _text(frame, f"{fps:5.1f} FPS", (w - 110, 20), 0.5, TEXT_DIM)
    dot_col = ACCENT2 if hands_detected else (90, 90, 110)
    cv2.circle(frame, (14, 34), 5, dot_col, -1, cv2.LINE_AA)
    cv2.circle(frame, (14, 34), 6, (255, 255, 255), 1, cv2.LINE_AA)
    _text(frame, f"TRACK {'x' + str(hands_detected) if hands_detected else '—'}",
          (26, 38), 0.42, TEXT if hands_detected else TEXT_DIM)
    chip_y, chip_h = 12, 24
    labels = ["1 RASENGAN", "2 CHIDORI", "3 SHADOW CLONE", "4 RASENSHIKEN"]
    x = w // 2 - 270
    for i, lab in enumerate(labels):
        active_chip = i == technique_idx
        bw = 130
        col = ACCENT if active_chip else PANEL_EDGE
        cv2.rectangle(frame, (x, chip_y), (x + bw, chip_y + chip_h),
                      col if active_chip else (40, 36, 48), -1)
        cv2.rectangle(frame, (x, chip_y), (x + bw, chip_y + chip_h), col, 1)
        _text(frame, lab, (x + 8, chip_y + 17), 0.42,
              (10, 12, 18) if active_chip else TEXT_DIM,
              2 if active_chip else 1)
        x += bw + 12
    badge = TECHNIQUE_NAMES.get(technique, "—")
    state = "ACTIVE" if active else "SELECTED"
    badge_col = ACCENT2 if active else ACCENT
    (tw, th), _ = cv2.getTextSize(badge, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 2)
    bx = w - 14 - tw - 110
    cv2.rectangle(frame, (bx - 6, 8), (bx + tw + 114, 8 + th + 16), PANEL, -1)
    cv2.rectangle(frame, (bx - 6, 8), (bx + tw + 114, 8 + th + 16), badge_col, 1)
    _text(frame, f"{badge}", (bx, 8 + th + 6), 0.5, badge_col, 2)
    _text(frame, state, (bx + tw + 14, 8 + th + 6), 0.42, TEXT_DIM)
    if sign_hint:
        _text(frame, sign_hint, (14, 70), 0.45, ACCENT2, 1)
    bx2, by = w - 190, 60
    for label, val, yoff in (("INT", intensity, 0), ("DEN", density, 22)):
        _text(frame, label, (bx2, by + yoff), 0.4, TEXT_DIM)
        cv2.rectangle(frame, (bx2 + 34, by + yoff - 8), (bx2 + 124, by + yoff + 2),
                      (45, 40, 55), -1)
        fill = int(min(1.0, max(0.0, val / 2.0)) * 90)
        cv2.rectangle(frame, (bx2 + 34, by + yoff - 8),
                      (bx2 + 34 + fill, by + yoff + 2), ACCENT, -1)
    if recording:
        cv2.circle(frame, (w - 170, 34), 6, REC, -1, cv2.LINE_AA)
        _text(frame, "REC", (w - 156, 38), 0.5, REC, 2)
    cv2.rectangle(frame, (0, h - 30), (w, h), PANEL, -1)
    cv2.line(frame, (0, h - 30), (w, h - 30), PANEL_EDGE, 1)
    help_txt = ("[1-4] select   [+/-] intensity   [d] density   "
                "[r] record   [s] screenshot   [h] help   [q] quit   "
                "gestures: hold hand sign to toggle")
    _text(frame, help_txt if show_help else "[h] show controls",
          (14, h - 10), 0.42, TEXT_DIM)
    return frame
