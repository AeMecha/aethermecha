"""Create new review presets only. Do not write to the source levels or sequences."""

from pathlib import Path
import sys

home = Path(__file__).resolve().parent
sys.path[:0] = [str(home.parent / "Meridian"), str(home.parent / "Contacts")]
import salvage
from workshop import G0, c, b, load, u

c.G = G0 + "/Together"
c.RAW = c.RAW.parent / "Together"
if not b.E.does_directory_exist(c.G):
    b.E.make_directory(c.G)
for line in (home / "jobs.txt").read_text().splitlines():
    job, scene, count, first = line.split()
    folder, part = scene.split("/")
    for a in ["L_", "LS_"]:
        assert b.E.does_asset_exist(G0 + "/" + folder + "/" + a + part)
    c.settings(part, job, int(first), int(first) + int(count), 1920, 3)
    cfg = load(c.G + "/MRQ_" + job)
    cfg.find_setting_by_class(
        u.MoviePipelineOutputSetting
    ).output_directory = u.DirectoryPath(
        "{project_dir}/Saved/MovieRenders/Together/" + job
    )
    cfg.find_or_add_setting_by_class(
        u.MoviePipelineCameraSetting
    ).shutter_timing = u.MoviePipelineShutterTiming.FRAME_OPEN
    b.save(cfg)
    print("HOME_READY", job, scene, first, count)
