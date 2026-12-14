"""Keep every subframe on the new lens at the Pressure House angle change."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import u, b, settings, G

settings("Works", "Reverse", 186, 187, 1920, 5)
cfg = u.load_asset(G + "/MRQ_Reverse")
cfg.find_or_add_setting_by_class(
    u.MoviePipelineCameraSetting
).shutter_timing = u.MoviePipelineShutterTiming.FRAME_OPEN
b.save(cfg)
print("WARMTH_READY")
