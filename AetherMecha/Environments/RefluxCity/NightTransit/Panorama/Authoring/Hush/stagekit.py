from pathlib import Path
import sys, json, math

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "Warmth")]
import common as c
from common import u, b, V

BASE = c.G
G = c.G = b.P + "/Hush"
RAW = c.RAW = c.RAW.parent / "Hush"
M = b.M
load = b.E.load_asset
D = "/Game/AetherMecha/Cinematics/RefluxCity/SensualPrime/HandoffCast"
SEATS = {"Jay": "Jay / observation seat", "Ryder": "Ryder / aisle seat"}


def setup(part, job, f, end, w, s):
    c.settings(part, job, f, end, w, s)
    cfg = load(G + "/MRQ_" + job)
    out = cfg.find_setting_by_class(u.MoviePipelineOutputSetting)
    out.output_directory = u.DirectoryPath(
        "{project_dir}/Saved/MovieRenders/Hush/" + job
    )
    if part == "Study":
        cfg.find_or_add_setting_by_class(
            u.MoviePipelineCameraSetting
        ).shutter_timing = u.MoviePipelineShutterTiming.FRAME_OPEN
        out.output_resolution = u.IntPoint(w, w)
        out.file_name_format = "{camera_name}_{frame_number}"
    b.save(cfg)


PRE = b.P + "/KiKi"
