from pathlib import Path
import sys, gzip, json

home = Path(__file__).resolve().parent
parent = home.parent / "Meridian"
sys.path[:0] = [str(parent), str(home.parent / "Contacts")]
import salvage
from proportions import axis_scale, section
from workshop import *
import workshop


G = c.G = workshop.G = G0 + "/Tact"
raw = c.RAW = c.RAW.parent / "Tact"
src = (parent / "play.py").read_text()
exec(src[src.index("def curve(") : src.index("def audio(")])
seq, actors = c.clone(G0 + "/Accord", "Workshop", "Workshop", "Workshop")
world = b.EDITOR.get_editor_world()
a = actors["Ryder"]


def binding(actor):
    return next(
        k for k in seq.get_bindings() if actor in seq.locate_bound_objects(k, world)
    )


exec(src[src.index("def move(") : src.index("def create(")])
with gzip.open(raw / "Ryder.json.gz", "rt") as handle:
    score = json.load(handle)


def clear(actor, kind):
    k = binding(actor)
    for track in k.find_tracks_by_type(kind):
        k.remove_track(track)
    return k


def install(seq, actors):
    global world
    world = b.EDITOR.get_editor_world()
    a = actors["Ryder"]
    original = binding(a)
    if "Ryder Tact" in actors:
        alt = actors["Ryder Tact"]
        k = binding(alt)
    else:
        alt = A.duplicate_actor(a)
        alt.set_actor_label("Ryder Tact")
        k = seq.add_possessable(alt)

    def visibility(actor, k, initial, events):
        clear(actor, u.MovieSceneVisibilityTrack)
        actor.set_actor_hidden_in_game(not initial)
        s = k.add_track(u.MovieSceneVisibilityTrack).add_section()
        s.set_range(-4, 891)
        ch = s.get_all_channels()[0]
        ch.set_default(initial)
        for i, val in [(-4, initial)] + events:
            ch.add_key(u.FrameNumber(i), val)

    # Only the active diagnostic page has readable digits. The inherited
    # idle texture is mirrored. Keep the truck on the preload page.
    for name, visible in [("Bench", True), ("BenchIdle", False)]:
        ob = actors[name]
        visibility(ob, binding(ob), visible, [])
    visibility(
        a, original, True, [(218, False), (469, True), (504, False), (561, True)]
    )
    visibility(alt, k, False, [(218, True), (469, False)])
    baseline = load(G0 + "/Aside/A_Ryder_Workshop")
    a.skeletal_mesh_component.set_animation(baseline)
    s = original.find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack)[
        0
    ].get_sections()[0]
    params = s.params
    params.animation = baseline
    s.params = params
    if "Ryder Tact" not in actors:
        alt.set_actor_transform(a.get_actor_transform(), False, True)
    if "Witness" not in seq.get_name():
        sys.path.insert(0, str(home))
        from import_local import ingest

        ingest(b, u, G, load, home, raw, alt)
        score["curves"].update(json.loads((raw / "Drape.json").read_text()))
        actor_animation(
            "Workshop",
            "Ryder",
            alt,
            clear(alt, u.MovieSceneSkeletalAnimationTrack),
            score,
            888,
        )
    else:
        sk = alt.skeletal_mesh_component
        sk.set_skeletal_mesh_asset(load(G + "/SK_Ryder_Tact"))
        anim = load(G + "/A_Ryder_Workshop")
        sk.set_animation(anim)
        s = (
            clear(alt, u.MovieSceneSkeletalAnimationTrack)
            .add_track(u.MovieSceneSkeletalAnimationTrack)
            .add_section()
        )
        s.set_range(0, 888)
        params = s.params
        params.animation = anim
        s.params = params
    with gzip.open(raw.parent / "Meridian/Workshop.json.gz", "rt") as handle:
        root = json.load(handle)["objects"]["Ryder"]
    move(clear(alt, u.MovieScene3DTransformTrack), alt, "Ryder", root, {}, 888, None)
    for name, data in score["objects"].items():
        obj = actors[name]
        move(clear(obj, u.MovieScene3DTransformTrack), obj, name, data, {}, 888, None)
    c.save(seq)


install(seq, actors)
if b.E.does_asset_exist(G + "/L_Witness"):
    seq, actors = c.clone(G, "Workshop", "Workshop", "Witness")
    install(seq, actors)
print("HOME_READY", G)
