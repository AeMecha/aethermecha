from pathlib import Path
import sys, gzip, json

home = Path(__file__).resolve().parent
parent = home.parent / "Meridian"
sys.path[:0] = [str(parent), str(home.parent / "Contacts")]
import salvage
from proportions import axis_scale, section
from workshop import *
import workshop


G = c.G = workshop.G = G0 + "/Threshold"
raw = c.RAW = c.RAW.parent / "Threshold"
src = (parent / "play.py").read_text()
exec(src[src.index("def curve(") : src.index("def create(")])
if not b.E.does_directory_exist(G):
    b.E.make_directory(G)


def track(ob):
    k = next(
        (k for k in seq.get_bindings() if ob in seq.locate_bound_objects(k, world)),
        None,
    ) or seq.add_possessable(ob)
    for t in k.find_tracks_by_type(u.MovieScene3DTransformTrack):
        k.remove_track(t)
    return k
