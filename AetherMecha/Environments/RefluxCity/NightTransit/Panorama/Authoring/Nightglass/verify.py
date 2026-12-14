"""Load each saved level afresh, compare to source timings and verify visible riders."""

import sys, json, gc
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
from line import c, b, u, G, load, SEATS, CAST, STOCK, cars


def cuts(seq):
    return sorted(
        [
            [s.get_start_frame(), s.get_end_frame()]
            for t in seq.find_tracks_by_type(u.MovieSceneCameraCutTrack)
            for s in t.get_sections()
        ]
    )


def sound(seq):
    return sorted(
        [
            [s.get_start_frame(), s.get_end_frame(), s.get_sound().get_path_name()]
            for t in seq.find_tracks_by_type(u.MovieSceneAudioTrack)
            for s in t.get_sections()
        ]
    )


def animation(seq, label):
    return (
        c.binding(seq, label)
        .find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack)[0]
        .get_sections()[0]
        .params.animation
    )


def verify():
    stock = load(STOCK + "/LS_Return")
    data = {}
    previous = json.loads((here.parent / "Warmth/Inspection.json").read_text())
    for part, start, stop in [
        ("Coach", 0, 1176),
        ("Works", 0, 330),
        ("Depths", 330, 504),
    ]:
        assert b.LEVEL.load_level(G + "/L_" + part)
        q = load(G + "/LS_" + part)
        world = b.EDITOR.get_editor_world()
        actors = {a.get_actor_label(): a for a in b.ACTORS.get_all_level_actors()}
        missing = [
            str(k.get_display_name())
            for k in q.get_bindings()
            if not q.locate_bound_objects(k, world)
        ]
        assert not missing, (part, missing)
        assert (q.get_playback_start(), q.get_playback_end()) == (start, stop)
        assert cuts(q) == previous[part]["cuts"]
        if part == "Coach":
            assert (
                cuts(q) == cuts(stock)
                and sound(q) == sound(stock)
                and len(sound(q)) == 2
            )
        info = data[part] = dict(
            bindings=len(q.get_bindings()),
            range=[start, stop],
            cuts=cuts(q),
            audio=sound(q),
            clips={},
        )
        for who, label in SEATS.items():
            if who == "Ryder":
                mesh = actors[label].skeletal_mesh_component
                assert mesh.get_material(mesh.get_material_index("Ryder_Iris")) == load(
                    G + "/MI_Ryder_Blue"
                )
                info["iris"] = "MI_Ryder_Blue"
                assert mesh.get_material(mesh.get_material_index("Ryder_Lens")) == load(
                    G + "/MI_Ryder_Amber"
                )
                info["lens"] = "MI_Ryder_Amber"
            clip = animation(q, label)
            assert clip == load(CAST + "/A_" + who + "_Acting")
            sk = actors[label].skeletal_mesh_component.skeletal_mesh_asset
            assert sk == load(
                CAST + "/SK_" + who + "_KiKi"
            ) and sk.skeleton == clip.get_editor_property("skeleton")
            assert len(sk.get_all_morph_target_names()) == 64
            assert clip.get_play_length() > 50
            info["clips"][label] = clip.get_name()
        for label in [
            "Harlan / off shift",
            "Neoma / by the vestibule rail",
            "Ivo / off shift",
            "Tomas / off shift",
        ]:
            act = animation(q, label)
            assert act and act == animation(stock, label), label
            info["clips"][label] = act.get_name()
        for i, name in enumerate(cars):
            skin = actors[name]
            shell = skin.static_mesh_component
            assert shell.get_material(shell.get_material_index("Pearl")) == load(
                STOCK + "/M_Milk"
            )
            for tag in ["Fascia", "Laminate", "Saloon", "Crown", "Bogies"]:
                target = (
                    actors["Night local / fitted metalwork " + str(i)]
                    if tag in ("Crown", "Bogies")
                    else skin
                )
                attached = actors["Hush / " + tag + " " + str(i)]
                assert attached.get_attach_parent_actor() == target
                assert (
                    target.get_actor_location() - attached.get_actor_location()
                ).length() < 0.01
            if part != "Coach":
                light = actors["Saloon / practical bank " + str(i + 1)].light_component
                assert (
                    light.intensity < 50
                    and light.get_light_color().b > light.get_light_color().r
                )
        assert actors["Ryder / aisle brass kicker"].light_component.intensity == 0
        for label in (
            "Jay / warm eyelight",
            "Jay / blue carriage practical",
            "Ryder / window book light",
            "Jay / window edge",
            "Neoma / passing sign",
            "Seating / soft reflected aisle light",
        ):
            color = actors[label].light_component.get_light_color()
            assert color.r < color.g < color.b
        print("MAP_CHECK", part, info)
    (here / "Validation.json").write_text(json.dumps(data, indent=2) + "\n")


verify()
gc.collect()
u.SystemLibrary.collect_garbage()
print("WARMTH_READY all maps checked")
