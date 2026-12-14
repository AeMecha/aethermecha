"""Keep the gallery clear of all temporal samples on the first ad frame."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from line import job

job("Coach", "Exchange", 340, 341, opening=True)
print("WARMTH_READY Exchange")
