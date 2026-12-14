"""Additional 24 fps short Path Tracer runs for validation. Reuse saved cameras."""

from pathlib import Path
import sys

home = Path(__file__).resolve().parent
sys.path[:0] = [str(home), str(home.parent / "Contacts")]
import salvage
from workshop import G0, c, b, load, u

c.G = G0 + "/PerformanceV2"
c.RAW = c.RAW.parent / "PerformanceV2"
for part, first, count in [
    ("Workshop", 319, 16),
    ("Delivery", 51, 18),
    ("Supper", 610, 18),
]:
    job = part + "MotionPath"
    c.settings(part, job, first, first + count, 960, 10)
    cfg = load(c.G + "/MRQ_" + job)
    cfg.find_setting_by_class(
        u.MoviePipelineOutputSetting
    ).output_directory = u.DirectoryPath(
        "{project_dir}/Saved/MovieRenders/PerformanceV2/" + job
    )
    cfg.find_or_add_setting_by_class(
        u.MoviePipelineCameraSetting
    ).shutter_timing = u.MoviePipelineShutterTiming.FRAME_OPEN
    b.save(cfg)
    print("HOME_READY", job, first, count)
