"""Two witness views using an independent sequence and cameras. No edits to LS_Workshop."""

from pathlib import Path
import sys

home = Path(__file__).resolve().parent
sys.path[:0] = [str(home.parent / "Meridian"), str(home.parent / "Contacts")]
import salvage
from workshop import *
import workshop

c.G = G0 + "/Purchase"
seq, actors = c.clone(c.G, "Workshop", "Workshop", "Witness")
for track in seq.find_tracks_by_type(u.MovieSceneCameraCutTrack):
    seq.remove_track(track)
t = seq.add_track(u.MovieSceneCameraCutTrack)
for label, pos, target, lens, start, end in [
    ("Overhead", (303, -18, 190), (303, -18, 96), 25, 0, 295),
    ("Grip", (302, 23, 117), (314, -13, 99), 37, 295, 429),
    ("Return", (305, -10, 171), (300, -16, 95), 30, 429, 888),
]:
    if label in actors:
        who = actors[label]
        who.set_actor_location_and_rotation(
            V(*pos),
            u.MathLibrary.find_look_at_rotation(V(*pos), V(*target)),
            False,
            True,
        )
        cc = who.get_cine_camera_component()
        cc.current_focal_length = lens
        focus = cc.focus_settings
        focus.manual_focus_distance = __import__("math").dist(pos, target)
        cc.focus_settings = focus
        k = next(
            k
            for k in seq.get_bindings()
            if who in seq.locate_bound_objects(k, b.EDITOR.get_editor_world())
        )
    else:
        k = make_camera(seq, label, pos, target, lens, 10)
    cut(seq, t, k, start, end)
c.save(seq)
job = "WorkshopWitness"
c.settings("Workshop", job, 235, 469, 1280, 2)
cfg = load(c.G + "/MRQ_" + job)
cfg.find_setting_by_class(
    u.MoviePipelineOutputSetting
).output_directory = u.DirectoryPath("{project_dir}/Saved/MovieRenders/Purchase/" + job)
b.save(cfg)
print("HOME_READY", "Witness")
