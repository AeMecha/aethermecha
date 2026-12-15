"""Two matched 24 fps excerpts and a camera scouting preset."""

from pathlib import Path
import sys

home = Path(__file__).resolve().parent
sys.path[:0] = [str(home.parent / "Meridian"), str(home.parent / "Contacts")]
import salvage
from workshop import G0, c, b, load, u

c.G = G0 + "/Accord"
c.RAW = c.RAW.parent / "Accord"
if not b.E.does_directory_exist(c.G):
    b.E.make_directory(c.G)
for variant, first, stop, width, samples in [
    ("Reaction", 504, 561, 1920, 3),
    ("Scout", 504, 561, 960, 2),
    ("DeliveryBounce", 64, 82, 1280, 3),
    ("DeliverySign", 323, 444, 1280, 3),
    ("SupperSign", 0, 202, 1280, 3),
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
        "{project_dir}/Saved/MovieRenders/Accord/" + job
    )
    cfg.find_or_add_setting_by_class(
        u.MoviePipelineCameraSetting
    ).shutter_timing = u.MoviePipelineShutterTiming.FRAME_OPEN
    b.save(cfg)
    print("HOME_READY", job, first, stop)
