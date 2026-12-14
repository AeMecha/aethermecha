"""Run in a fresh Unreal session. Verify the source performance, timing and car attachment graph."""

import sys, json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from stagekit import *

assert b.LEVEL.load_level(G + "/L_Coach")
world = b.EDITOR.get_editor_world()


def cuts(q):
    return sorted(
        [
            [s.get_start_frame(), s.get_end_frame()]
            for s in q.find_tracks_by_type(u.MovieSceneCameraCutTrack)[0].get_sections()
        ]
    )


def voices(q):
    return sorted(
        [
            [s.get_start_frame(), s.get_end_frame(), s.get_sound().get_path_name()]
            for t in q.find_tracks_by_type(u.MovieSceneAudioTrack)
            for s in t.get_sections()
        ]
    )


old = load(PRE + "/LS_Coach")
out = {}
for nm in ["Coach", "Wide", "Pane", "Close", "Medium", "Crossing", "Return"]:
    if nm == "Close" and b.E.does_asset_exist(G + "/L_Crossing"):
        assert b.LEVEL.load_level(G + "/L_Crossing")
        world = b.EDITOR.get_editor_world()
    if not b.E.does_asset_exist(G + "/LS_" + nm):
        continue
    if nm == "Return":
        assert b.LEVEL.load_level(G + "/L_Return")
        world = b.EDITOR.get_editor_world()
    q = load(G + "/LS_" + nm)
    missing = [
        str(k.get_display_name())
        for k in q.get_bindings()
        if not q.locate_bound_objects(k, world)
    ]
    assert not missing, missing
    assert cuts(q) == cuts(old) and voices(q) == voices(old)
    out[nm] = len(q.get_bindings())
    for who, label in SEATS.items():
        k = c.binding(q, label)
        assert q.locate_bound_objects(k, world)[
            0
        ].skeletal_mesh_component.skeletal_mesh_asset == load(
            PRE + "/SK_" + who + "_KiKi"
        )
        assert k.find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack)[
            0
        ].get_sections()[0].params.animation == load(PRE + "/A_" + who + "_Acting")
out["audio"] = voices(old)
out["cuts"] = cuts(old)
actors = {a.get_actor_label(): a for a in b.ACTORS.get_all_level_actors()}
out["seats"] = SEATS
out["stock"] = {}
for i, name in enumerate(
    ["Passenger car / lower line", "Night local / coach 1", "Night local / coach 2"]
):
    root = actors[name]
    parts = ["Saloon", "Fascia", "Laminate"]
    if "Crossing" in out:
        parts.extend(["Crown", "Bogies"])
        expected = actors["Night local / fitted metalwork " + str(i)]
        assert expected.static_mesh_component.static_mesh == load(
            G + "/SM_RM_Pressings"
        )
    for part in parts:
        a = actors["Hush / " + part + " " + str(i)]
        if part in ["Crown", "Bogies"]:
            root = expected
        assert a.get_attach_parent_actor() == root, part
        assert (a.get_actor_location() - root.get_actor_location()).length() < 0.01
for name in sorted((HERE / "Source").glob("*.fbx")):
    m = load(G + "/" + name.stem)
    assert m and all(s.material_interface for s in m.static_materials)
    out["stock"][m.get_name()] = {
        "triangles": m.get_num_triangles(0),
        "slots": [str(s.material_slot_name) for s in m.static_materials],
    }
(HERE / "Validation.json").write_text(json.dumps(out, indent=2) + "\n")
print("WARMTH_READY", list(out))
