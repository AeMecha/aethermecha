import unreal as u
import json
from pathlib import Path

base = "/Game/AetherMecha/Cinematics/RefluxCity/NightTransit/Panorama/"
u.get_editor_subsystem(u.LevelEditorSubsystem).load_level(base + "Nightglass/L_Coach")
ae = u.AnimPoseExtensions
survey = {}
for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors():
    label = a.get_actor_label()
    if label not in ("Jay / observation seat", "Ryder / aisle seat"):
        continue
    n = label.split(" ")[0]
    sk = a.skeletal_mesh_component
    mesh = sk.skeletal_mesh_asset
    clip = u.load_asset(base + "KiKi/A_" + n + "_Acting")
    poses = {}
    for frame in (0, 712, 806, 821, 826, 861, 963):
        pose = ae.get_anim_pose_at_time(clip, frame / 24, u.AnimPoseEvaluationOptions())
        bones = {}
        for i in range(sk.get_num_bones()):
            name = sk.get_bone_name(i)
            if any(
                str(name).endswith(p)
                for p in [
                    "Hand",
                    "UpperArm",
                    "LowerArm",
                    "Head",
                    "Foot",
                    "ToeBase",
                    "Toes",
                    "Hips",
                    "LowerLeg",
                    "Middle3",
                    "Neck",
                ]
            ):
                t = ae.get_bone_pose(pose, name, u.AnimPoseSpaces.WORLD)
                bones[str(name)] = [round(getattr(t.translation, j), 2) for j in "xyz"]
        poses[frame] = bones
    survey[n] = dict(
        asset=mesh.get_path_name(),
        skeleton=mesh.skeleton.get_path_name(),
        pose=poses,
        scale=list(a.get_actor_scale3d().to_tuple()),
        mats={
            str(k): sk.get_material(i).get_path_name()
            for i, k in enumerate(sk.get_material_slot_names())
            if sk.get_material(i) != mesh.materials[i].material_interface
        },
    )
Path(__file__).with_name("Seats.json").write_text(json.dumps(survey, indent=2))
print("HOME_READY", list(survey.keys()))
