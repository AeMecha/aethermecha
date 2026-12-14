"""Update only the revised workshop pose keys and render the complete control insert."""

from pathlib import Path
import sys

home = Path(__file__).resolve().parent
sys.path[:0] = [str(home), str(home.parent / "Contacts")]
import salvage
from workshop import G0, c, b, load, u
import gzip, json

c.G = G0 + "/Refinement"
c.RAW = c.RAW.parent / "Refinement"
anim = load(c.G + "/A_Ryder_Workshop")
with gzip.open(c.RAW / "Workshop.json.gz", "rt") as h:
    pose = json.load(h)["characters"]["Ryder"]["bones"]
ctrl = anim.controller
ctrl.open_bracket("Relax idle fingers on the test switch", False)
try:
    for name, keys in pose.items():
        if name.startswith("J_Bip_R_") and any(
            name.startswith("J_Bip_R_" + k)
            for k in [
                "UpperArm",
                "LowerArm",
                "Hand",
                "Index",
                "Little",
                "Middle",
                "Thumb",
                "Ring",
            ]
        ):
            assert ctrl.set_bone_track_keys(
                name,
                [u.Vector(*k[:3]) for k in keys],
                [u.Quat(*k[3:]) for k in keys],
                [u.Vector(1, 1, 1)] * len(keys),
            ), name
finally:
    ctrl.close_bracket(False)
b.save(anim)
job = "WorkshopPanel"
c.settings("Workshop", job, 504, 561, 1280, 3)
cfg = load(c.G + "/MRQ_" + job)
cfg.find_setting_by_class(
    u.MoviePipelineOutputSetting
).output_directory = u.DirectoryPath(
    "{project_dir}/Saved/MovieRenders/Refinement/" + job
)
cfg.find_or_add_setting_by_class(
    u.MoviePipelineCameraSetting
).shutter_timing = u.MoviePipelineShutterTiming.FRAME_OPEN
b.save(cfg)
print("HOME_READY", job, 504, 57)
