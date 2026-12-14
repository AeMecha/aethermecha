import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import settings

for part, job, f, end, w, s in [
    ("Depths", "PrintDepth", 408, 409, 2560, 1),
    ("Coach", "QuietPath", 573, 574, 2560, 40),
    ("Coach", "FriendPath", 744, 745, 2560, 40),
    ("Coach", "SmilePath", 826, 827, 2560, 40),
    ("Works", "WindowPath", 19, 20, 2560, 40),
    ("Coach", "Glance", 800, 831, 1280, 3),
    ("Coach", "Whisper", 0, 35, 1280, 3),
    ("Coach", "Return", 1112, 1144, 1280, 3),
    ("Coach", "Lean", 713, 739, 1280, 3),
    ("Works", "Junction", 168, 204, 1280, 3),
    ("Depths", "Drift", 397, 422, 1280, 3),
    ("Depths", "DriftDepth", 397, 422, 1280, 1),
]:
    settings(part, job, f, end, w, s)
print("WARMTH_READY")
