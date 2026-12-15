"""Limit the asset and take to the approved insert. Keep the adjacent shots on KiKi."""

from pathlib import Path
import sys, gzip, json

home = Path(__file__).resolve().parent
parent = home.parent / "Meridian"
sys.path[:0] = [str(parent), str(home.parent / "Contacts")]
import salvage
from proportions import axis_scale, section
from workshop import *
import workshop

sys.path.insert(0, str(home))
from import_mesh import ingest

G = c.G = workshop.G = G0 + "/Accord"
raw = c.RAW = c.RAW.parent / "Accord"
src = (parent / "play.py").read_text()
exec(src[src.index("def curve(") : src.index("def audio(")])
seq, actors = c.clone(G0 + "/Aside", "Workshop", "Workshop", "Workshop")
world = b.EDITOR.get_editor_world()
a = actors["Ryder"]


def binding(actor):
    return next(
        k for k in seq.get_bindings() if actor in seq.locate_bound_objects(k, world)
    )


def visibility(actor, k, take):
    for track in k.find_tracks_by_type(u.MovieSceneVisibilityTrack):
        k.remove_track(track)
    actor.set_actor_hidden_in_game(take)
    s = k.add_track(u.MovieSceneVisibilityTrack).add_section()
    s.set_range(-4, 891)
    ch = s.get_all_channels()[0]
    ch.set_default(not take)
    for f, v in [(-4, not take), (504, take), (561, not take)]:
        ch.add_key(u.FrameNumber(f), v)


def animation(k):
    return k.find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack)[0].get_sections()[
        0
    ]


orig = binding(a)
d = json.loads((home / "UE.json").read_text())
sk = a.skeletal_mesh_component
if sk.skeletal_mesh_asset.get_name() != "SK_Ryder_KiKi":
    sk.set_skeletal_mesh_asset(load(d["mesh"].split(".")[0]))
    for j, slot in enumerate(sk.skeletal_mesh_asset.materials):
        sk.set_material(
            j, load(d["materials"][str(slot.material_slot_name)].split(".")[0])
        )
    take = load(G0 + "/Aside/A_Ryder_Workshop")
    sk.set_animation(take)
    sec = animation(orig)
    params = sec.params
    params.animation = take
    sec.params = params
name = "Ryder Accord"
if name not in actors:
    alt = A.duplicate_actor(a)
    alt.set_actor_label(name)
    k = seq.add_possessable(alt)
else:
    alt = actors[name]
    k = binding(alt)
alt.set_actor_transform(a.get_actor_transform(), False, True)
# Confirm the original transform track holds stationary for the whole cut.
section0 = orig.find_tracks_by_type(u.MovieScene3DTransformTrack)[0].get_sections()[0]
for ch in section0.get_all_channels():
    keys = ch.get_keys()
    if keys:
        stretch = [t for t in keys if 503 <= t.get_time().frame_number.value <= 562]
        assert len({round(t.get_value(), 4) for t in stretch}) <= 1
ingest(b, u, G, load, home, raw, alt)
for track in k.find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack):
    k.remove_track(track)
with gzip.open(raw / "Ryder.json.gz", "rt") as stream:
    actor_animation("Workshop", "Ryder", alt, k, json.load(stream), 888)
visibility(a, orig, False)
visibility(alt, k, True)
c.save(seq)
print("HOME_READY", G)
