"""Change only the existing insert camera and local Ryder animation in a copy."""

import sys, gzip, json, math
from pathlib import Path

home = Path(__file__).resolve().parent
parent = home.parent / "Meridian"
sys.path[:0] = [str(parent), str(home.parent / "Contacts")]
import salvage
from proportions import axis_scale, section
from workshop import *
import workshop

G = c.G = workshop.G = G0 + "/Aside"
raw = c.RAW = c.RAW.parent / "Aside"
src = (parent / "play.py").read_text()
exec(src[src.index("def curve(") : src.index("def audio(")])
seq, actors = c.clone(G0 + "/Meridian", "Workshop", "Workshop", "Workshop")
actor = actors["Ryder"]
world = b.EDITOR.get_editor_world()
binding = next(
    k for k in seq.get_bindings() if actor in seq.locate_bound_objects(k, world)
)
for track in binding.find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack):
    binding.remove_track(track)
with gzip.open(raw / "Ryder.json.gz", "rt") as stream:
    actor_animation("Workshop", "Ryder", actor, binding, json.load(stream), 888)
camera = actors["Workshop 11"]
p = (333, 76, 121)
target = (265, -3, 109.8)
mm = 38.5
eye = (259, 3, 119)
camera.set_actor_location_and_rotation(
    V(*p), u.MathLibrary.find_look_at_rotation(V(*p), V(*target)), False, True
)
cc = camera.get_cine_camera_component()
cc.current_focal_length = mm
cc.current_aperture = 4.5
f = cc.focus_settings
f.manual_focus_distance = math.dist(p, eye)
cc.focus_settings = f
c.save(seq)
print("HOME_READY", camera.get_actor_label(), cc.current_focal_length)
