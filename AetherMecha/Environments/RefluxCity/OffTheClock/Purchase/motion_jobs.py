"""Two matched 24 fps excerpts and a camera scouting preset."""

from pathlib import Path
import sys

home = Path(__file__).resolve().parent
sys.path[:0] = [str(home.parent / "Meridian"), str(home.parent / "Contacts")]
import salvage
from workshop import G0, c, b, load, u

c.G = G0 + "/Purchase"
c.RAW = c.RAW.parent / "Purchase"
if not b.E.does_directory_exist(c.G):
    b.E.make_directory(c.G)
for variant, first, stop, width, samples in [
    ("Before", 216, 504, 1920, 3),
    ("After", 218, 470, 1920, 3),
    ("Proof", 432, 470, 960, 2),
]:
    part = next(
        (k for k in ("Delivery", "Supper") if variant.startswith(k)), "Workshop"
    )
    job = "Workshop" + variant if part == "Workshop" else variant
    c.settings(part, job, first, stop, width, samples)
    cfg = load(c.G + "/MRQ_" + job)
    cfg.find_setting_by_class(
        u.MoviePipelineOutputSetting
    ).output_directory = u.DirectoryPath(
        "{project_dir}/Saved/MovieRenders/Purchase/" + job
    )
    cfg.find_or_add_setting_by_class(
        u.MoviePipelineCameraSetting
    ).shutter_timing = u.MoviePipelineShutterTiming.FRAME_OPEN
    b.save(cfg)
    print("HOME_READY", job, first, stop)
