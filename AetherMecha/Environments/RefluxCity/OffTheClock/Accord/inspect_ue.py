import unreal as u, json
from pathlib import Path

here = Path(__file__).resolve().parent
g = "/Game/AetherMecha/Cinematics/RefluxCity/OffTheClock/Aside"
u.get_editor_subsystem(u.LevelEditorSubsystem).load_level(g + "/L_Workshop")
actors = {
    a.get_actor_label(): a
    for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()
}
sk = actors["Ryder"].skeletal_mesh_component
mesh = sk.skeletal_mesh_asset
seq = u.load_asset(g + "/LS_Workshop")
data = dict(
    mesh=mesh.get_path_name(),
    sk=mesh.skeleton.get_path_name(),
    morphs=list(map(str, mesh.get_all_morph_target_names())),
    materials={},
    scene={},
    tracks={},
)
for i, slot in enumerate(mesh.materials):
    mat = sk.get_material(i)
    data["materials"][str(slot.material_slot_name)] = mat.get_path_name()
for n in ["Jay", "Ryder", "Workshop 11"]:
    actor = actors[n]
    data["scene"][n] = [
        str(actor.get_actor_location()),
        str(actor.get_actor_rotation()),
        str(actor.get_actor_scale3d()),
    ]
for k in seq.get_bindings():
    if str(k.get_display_name()) in data["scene"]:
        data["tracks"][str(k.get_display_name())] = [
            [
                str(tr.get_class().get_name()),
                [[s.get_start_frame(), s.get_end_frame()] for s in tr.get_sections()],
            ]
            for tr in k.get_tracks()
        ]
(here / "UE.json").write_text(json.dumps(data, indent=2) + "\n")
print("HOME_READY", data["mesh"])
