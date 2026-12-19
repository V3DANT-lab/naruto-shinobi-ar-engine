"""Configuration constants for the Naruto Shinobi AR Engine."""

import os

# ---------------------------------------------------------------------------
# Camera / display
# ---------------------------------------------------------------------------
CAMERA_INDEX = int(os.environ.get("NARUTO_CAMERA_INDEX", "0"))
FRAME_WIDTH = int(os.environ.get("NARUTO_FRAME_WIDTH", "960"))
FRAME_HEIGHT = int(os.environ.get("NARUTO_FRAME_HEIGHT", "540"))
FLIP_HORIZONTAL = True
FPS_DISPLAY = True
TARGET_FPS = 30

# ---------------------------------------------------------------------------
# MediaPipe hands
# ---------------------------------------------------------------------------
HAND_STATIC_IMAGE_MODE = False
HAND_MAX_NUM_HANDS = 1
HAND_MODEL_COMPLEXITY = 1
HAND_MIN_DETECTION_CONFIDENCE = 0.6
HAND_MIN_TRACKING_CONFIDENCE = 0.5

# Technique activation cooldown (seconds) between gesture switches
GESTURE_COOLDOWN = 1.0
TOGGLE_COOLDOWN = 0.6

# ---------------------------------------------------------------------------
# Performance / trail
# ---------------------------------------------------------------------------
MAX_TRAIL_POINTS = 60
PARTICLE_CAP = 700
SMOOTH_ALPHA = 0.50
VELOCITY_ALPHA = 0.35
INTENSITY_DEFAULT = 1.0
DENSITY_DEFAULT = 1.0

# Gesture hold times (seconds) before a sign activates / toggles a technique
SIGN_HOLD = {
    "rasengan": 0.5,
    "chidori": 0.5,
    "shadow_clone": 0.7,
    "rasenshuriken": 0.9,
}

# ---------------------------------------------------------------------------
# Rasengan tunables
# ---------------------------------------------------------------------------
RASENGAN_LAYERS = 5
RASENGAN_RIBBONS = 6
RASENGAN_BASE_RADIUS = 70
RASENGAN_ROT_SPEED = 2.6
RASENGAN_PARTICLES_PER_LAYER = 18
RASENGAN_FOLLOW_ALPHA = 0.45
RASENGAN_HEIGHT_OFFSET = -95
RASENGAN_COLOR = (255, 220, 60)

# ---------------------------------------------------------------------------
# Chidori tunables
# ---------------------------------------------------------------------------
CHIDORI_ARCS = 12
CHIDORI_SPARKS = 20
CHIDORI_BRANCH_DEPTH = 3
CHIDORI_BRANCH_COUNT = 6
CHIDORI_ARC_LENGTH = 120
CHIDORI_SPARK_RATE = 8
CHIDORI_FOLLOW_ALPHA = 0.4

# ---------------------------------------------------------------------------
# Shadow Clone tunables
# ---------------------------------------------------------------------------
SHADOW_CLONE_FRAMES = 8
SHADOW_CLONE_ALPHA = 0.35
SHADOW_CLONE_OUTLINE = True
SHADOW_CLONE_ALPHA_START = 0.30
SHADOW_CLONE_ALPHA_STEP = 0.055

# ---------------------------------------------------------------------------
# Rasenshuriken tunables
# ---------------------------------------------------------------------------
RASENSHIKEN_BLADES = 5
RASENSHIKEN_BLADE_LENGTH = 75
RASENSHIKEN_ROT_SPEED = 3.4
RASENSHIKEN_TRAIL_RINGS = 3
RASENSHIKEN_RELEASE_SPEED = 220
RASENSHIKEN_FOLLOW_ALPHA = 0.4

# ---------------------------------------------------------------------------
# Post-process
# ---------------------------------------------------------------------------
BLOOM_STRENGTH = 0.65
MOTION_BLUR = 0.30

# ---------------------------------------------------------------------------
# Palette (BGR)
# ---------------------------------------------------------------------------
UI_PANEL = (20, 20, 20)
UI_TEXT = (235, 235, 235)
UI_ACCENT = (60, 180, 255)
UI_WARN = (60, 90, 255)

NARUTO_BLUE = (255, 140, 30)
NARUTO_CYAN = (255, 255, 60)
NARUTO_WHITE = (255, 255, 255)
NARUTO_CORE = (255, 255, 220)
NARUTO_PURPLE = (220, 110, 200)
NARUTO_OUTLINE = (255, 255, 240)
NARUTO_AMBER = (60, 180, 240)

# ---------------------------------------------------------------------------
# Hand sign patterns: (thumb, index, middle, ring, pinky) -> technique id
# ---------------------------------------------------------------------------
HAND_SIGNS = [
    ("rasengan", "Rasengan", (1, 1, 1, 1, 1)),
    ("chidori", "Chidori", (1, 1, 0, 0, 0)),
    ("shadow_clone", "Shadow Clone", (0, 1, 1, 0, 0)),
    ("rasenshuriken", "Rasenshuriken", (0, 0, 0, 0, 0)),
]

TECHNIQUE_NAMES = {
    "rasengan": "Rasengan",
    "chidori": "Chidori",
    "shadow_clone": "Shadow Clone",
    "rasenshuriken": "Rasenshuriken",
}

TECHNIQUE_LABELS = [
    "1 RASENGAN",
    "2 CHIDORI",
    "3 SHADOW CLONE",
    "4 RASENSHIKEN",
]
TECHNIQUE_KEYS = {
    ord("1"): "rasengan",
    ord("2"): "chidori",
    ord("3"): "shadow_clone",
    ord("4"): "rasenshuriken",
}
