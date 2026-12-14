"""Additional 24 fps short Lumen runs for validation. Reuse saved cameras."""

from pathlib import Path
import sys

home = Path(__file__).resolve().parent
sys.path[:0] = [str(home), str(home.parent / "Contacts")]
import salvage
from workshop import G0, c, b, load, u

c.G = G0 + "/Meridian"
c.RAW = c.RAW.parent / "Meridian"
from trials import tests

for job, (part, first, end) in tests.items():
    import os

    if part not in os.getenv("TAKES", "Workshop Delivery Supper").split():
        continue
    count = end - first
    c.settings(part, job, first, end, 800 if job.startswith("Body") else 1280, 2 if job.startswith("Body") else 3)
    cfg = load(c.G + "/MRQ_" + job)
    cfg.find_setting_by_class(
        u.MoviePipelineOutputSetting
    ).output_directory = u.DirectoryPath(
        "{project_dir}/Saved/MovieRenders/Meridian/" + job
    )
    cfg.find_or_add_setting_by_class(
        u.MoviePipelineCameraSetting
    ).shutter_timing = u.MoviePipelineShutterTiming.FRAME_OPEN
    b.save(cfg)
    print("HOME_READY", job, first, count)
