import unreal as u
import json
from pathlib import Path

root = Path(__file__).parent
base = "/Game/AetherMecha/Cinematics/RefluxCity/OffTheClock/"
loc = base + "Residence/"


def cameras():
    result = {}
    for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors():
        if isinstance(a, u.CineCameraActor):
            c = a.get_cine_camera_component()
            r = a.get_actor_rotation()
            result[a.get_actor_label()] = [
                list(a.get_actor_location().to_tuple()),
                [r.pitch, r.yaw, r.roll],
                c.current_focal_length,
                c.current_aperture,
                c.focus_settings.manual_focus_distance,
                c.filmback.sensor_width,
                c.filmback.sensor_height,
            ]
    return result


assert u.get_editor_subsystem(u.LevelEditorSubsystem).load_level(base + "L_TransferSix")
baseline = cameras()

assert u.get_editor_subsystem(u.LevelEditorSubsystem).load_level(loc + "L_Residence")
seq = u.load_asset(loc + "LS_Residence")
world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
assert baseline == cameras() and len(baseline) == 4
result = {"matched": baseline}
root0 = root.parent / "Authoring"
source = json.loads((root0 / "Seats.json").read_text())
data = json.loads((root / "Residence.json").read_text())
modules = {
    k: v
    for k, v in json.loads((root0 / "Modules.json").read_text()).items()
    if k[6:] not in data["replace"]
}
modules.update(data["modules"])
bulbs = 0

found = set()
mesh_tools = u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
unused = {}
for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors():
    if "OffClockStudy" not in map(str, a.tags):
        continue
    if isinstance(a, u.StaticMeshActor):
        sc = a.static_mesh_component
        assert sc.static_mesh
        b, e = a.get_actor_bounds(False)
        name = sc.static_mesh.get_name()
        assert name in modules or a.get_actor_label() in [
            "Shop stool",
            "Reclaimed transit seat",
            "Shift clothes",
            "Garage drawers",
            "Sink and hotplate",
        ], name
        if name in modules:
            found.add(name)
            config = modules[name]
            assert name in ["SM_RM_Leaf", "SM_RM_FootLeaf"] or all(
                abs(i * 100 - j) < 0.025
                for i, j in zip(
                    config["home_origin"], a.get_actor_location().to_tuple()
                )
            ), name
            assert all(sc.get_material(i) for i in range(sc.get_num_materials())), name
            slots = list(map(str, sc.get_material_slot_names()))
            # Reimport may preserve old, unreferenced slots. Validate actual drawn sections.
            active = {
                slots[mesh_tools.get_lod_material_slot(sc.static_mesh, 0, i)]
                for i in range(sc.static_mesh.get_num_sections(0))
            }
            assert active == set(config["slots"]), (name, active, config["slots"])
            if active != set(slots):
                unused[name] = sorted(set(slots) - active)
        result[a.get_actor_label()] = [
            list(b.to_tuple()),
            list(e.to_tuple()),
            sc.static_mesh.get_num_triangles(0),
        ]
    elif isinstance(a, u.SkeletalMeshActor):
        sk = a.skeletal_mesh_component
        ref = source[a.get_actor_label()]
        assert sk.skeletal_mesh_asset.get_path_name() == ref["asset"]
        for key, path in ref["mats"].items():
            assert sk.get_material(sk.get_material_index(key)).get_path_name() == path
        result[a.get_actor_label()] = [
            sk.skeletal_mesh_asset.get_path_name(),
            len(sk.skeletal_mesh_asset.get_all_morph_target_names()),
        ]
    elif isinstance(a, u.PointLight) and a.get_actor_label().startswith("Garland "):
        bulbs += 1
    elif isinstance(a, u.CineCameraActor):
        result[a.get_actor_label() + " view"] = (
            a.get_cine_camera_component().current_focal_length
        )
assert bulbs == len(data["lights"]), bulbs
result["bulbs"] = bulbs
for key, record in data["prints"].items():
    instance = u.load_asset(loc + "MI_" + key)
    tex = u.MaterialEditingLibrary.get_material_instance_texture_parameter_value(
        instance, "Print"
    )
    assert tex.get_name() == "T_" + key and tex.get_editor_property("srgb")
    assert [tex.blueprint_get_size_x(), tex.blueprint_get_size_y()] == record["pixels"]
assert found == set(modules), set(modules) - found
for who in ("Jay", "Ryder"):
    assert result[who][1] == 64
for screen, target in [
    ("Console", (20, -153.8, 117.4)),
    ("Bench", (327.6, 44.3, 106.6)),
]:
    assert max(abs(i - j) for i, j in zip(result[screen][0], target)) < 0.03
assert len(seq.get_bindings()) == 6
for k in seq.get_bindings():
    obj = seq.locate_bound_objects(k, world)
    assert len(obj) == 1 and isinstance(
        obj[0], (u.SkeletalMeshActor, u.CineCameraActor)
    )
    assert obj[0].get_actor_label() == str(k.get_display_name())
cuts = seq.find_tracks_by_type(u.MovieSceneCameraCutTrack)[0].get_sections()
result["gates"] = sorted([s.get_start_frame(), s.get_end_frame()] for s in cuts)
assert result["gates"] == [[i, i + 1] for i in range(4)]
result["unused_slots"] = unused
(root / "Reopened.json").write_text(json.dumps(result, indent=2))
print("HOME_READY", len(result))
