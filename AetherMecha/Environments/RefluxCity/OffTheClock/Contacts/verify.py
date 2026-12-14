"""Reopen both maps without saving and exercise actual Unreal shutter collision."""

from pathlib import Path
import json, math, sys
import unreal as u

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root))
from states import props, N, end, count, shutter

game = "/Game/AetherMecha/Cinematics/RefluxCity/OffTheClock/Contacts/"
prior = root.parent / "Residence"
base = json.loads((prior / "Reopened.json").read_text())["matched"]
seats = json.loads((root.parent / "Authoring" / "Seats.json").read_text())
results = {}
V = u.Vector
mesh_tools = u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
for name, stop in [("Preflight", 6), ("Contacts", end)]:
    assert u.get_editor_subsystem(u.LevelEditorSubsystem).load_level(game + "L_" + name)
    seq = u.load_asset(game + "LS_" + name)
    world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
    actors = {
        a.get_actor_label(): a
        for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()
    }
    assert seq.get_playback_start() == 0 and seq.get_playback_end() == stop
    links = []
    for item in seq.get_bindings():
        obj = seq.locate_bound_objects(item, world)
        assert len(obj) == 1, str(item.get_display_name())
        links.append(obj[0].get_actor_label())
    assert len(set(links)) == len(links)
    gates = sorted(
        [s.get_start_frame(), s.get_end_frame()]
        for s in seq.find_tracks_by_type(u.MovieSceneCameraCutTrack)[0].get_sections()
    )
    assert (
        gates[0][0] == 0
        and gates[-1][1] == stop
        and all(a[1] == b[0] for a, b in zip(gates, gates[1:]))
    )
    report = results[name] = dict(bindings=links, gates=gates)
    assert "Cap fibres" not in actors
    hair = actors["Jay full hair"]
    assert hair.get_attach_parent_actor() == actors["Jay"]
    assert str(hair.get_attach_parent_socket_name()) == "J_Bip_C_Head"
    report["groom"] = (
        hair.get_component_by_class(u.GroomComponent)
        .get_editor_property("groom_asset")
        .get_name()
    )
    assert report["groom"] == "GR_Jay_CloudLayers"
    hat = actors["On the table"]
    assert hat.static_mesh_component.static_mesh.get_name() == "SM_RM_OffDuty"
    assert (
        math.dist(hat.get_actor_location().to_tuple(), (-130.2, -104.5, 41.25)) < 0.01
    )
    for who in ["Jay", "Ryder"]:
        sk = actors[who].skeletal_mesh_component
        assert sk.skeletal_mesh_asset.get_path_name() == seats[who]["asset"]
        for slot, material in seats[who]["mats"].items():
            actual = sk.get_material(sk.get_material_index(slot))
            if slot == "JayRef_Knit":
                assert actual.get_name() == "M_CloudCardMask"
            else:
                assert actual.get_path_name() == material
        report[who] = len(sk.skeletal_mesh_asset.get_all_morph_target_names())
        assert report[who] == 64
    assert (
        sk
        and actors["Jay"]
        .skeletal_mesh_component.get_material(
            actors["Jay"].skeletal_mesh_component.get_material_index("JayRef_Knit")
        )
        .get_name()
        == "M_CloudCardMask"
    )
    if name == "Preflight":
        for label, source in base.items():
            a = actors[label]
            r = a.get_actor_rotation()
            cc = a.get_cine_camera_component()
            actual = [
                *a.get_actor_location().to_tuple(),
                r.pitch,
                r.yaw,
                r.roll,
                cc.current_focal_length,
                cc.current_aperture,
                cc.focus_settings.manual_focus_distance,
                cc.filmback.sensor_width,
                cc.filmback.sensor_height,
            ]
            assert math.dist(actual, [*source[0], *source[1], *source[2:]]) < 0.001
        report["matched"] = list(base)
        continue
    assert set(props(5)).issubset(set(links))
    snd = seq.find_tracks_by_type(u.MovieSceneAudioTrack)[0].get_sections()[0]
    assert (
        snd.get_sound().get_name() == "SW_FoldImpact"
        and snd.get_start_frame() == N + 12
        and snd.get_end_frame() == N + 84
    )
    report["impact"] = [
        snd.get_start_frame(),
        snd.get_end_frame(),
        snd.get_sound().duration,
    ]
    parts = json.loads((root / "Parts.json").read_text())
    installed = {}
    for a in actors.values():
        if not isinstance(a, u.StaticMeshActor):
            continue
        sc = a.static_mesh_component
        sm = sc.static_mesh
        if sm.get_name() not in parts:
            continue
        slots = list(map(str, sc.get_material_slot_names()))
        drawn = {
            mesh_tools.get_lod_material_slot(sm, 0, j)
            for j in range(sm.get_num_sections(0))
        }
        assert all(sc.get_material(j) for j in drawn)
        assert {slots[j] for j in drawn} == set(parts[sm.get_name()]["slots"]), (
            sm.get_name()
        )
        installed[sm.get_name()] = sm.get_num_triangles(0)
    assert set(installed) == set(parts), set(parts) - set(installed)
    report["installed"] = installed
    leaves = [actors["Shutter %02d" % i] for i in range(count)]
    testfile = (prior / "check_door.py").read_text()
    exec(testfile[testfile.index("def place(") : testfile.index("checks =")])
    traces = {}
    try:
        for t in [0, 0.5, 1]:
            place(t)
            for a in leaves:
                sc = a.static_mesh_component
                assert (
                    a.get_actor_enable_collision()
                    and mesh_tools.get_simple_collision_count(sc.static_mesh) == 1
                )
            traces[t] = [
                (x, z, test(x, z))
                for x in [-74, -35, 0, 35, 74]
                for z in [10, 22, 48, 98, 113, 128, 149, 190, 210]
            ]
            for x, z, y in traces[t]:
                assert (y is None) == (z + 3 < 100 * (shutter(0, t)[2] - 0.072)), (
                    t,
                    x,
                    z,
                    y,
                )
    finally:
        place(1)
    report["shutter_cm"] = traces
(root / "Reopened.json").write_text(json.dumps(results, indent=2))
print("HOME_READY", len(links), gates, len(installed))
