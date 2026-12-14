"""All ranges are half-open in local sequence time at 24 fps."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import settings

settings("Works", "Crossing", 0, 330, 1920, 5)
settings("Depths", "City", 330, 504, 1920, 5)
settings("Depths", "CityDepth", 330, 504, 1920, 1)
settings("Coach", "Coaches", 0, 1176, 1920, 5)
print("WARMTH_READY")
