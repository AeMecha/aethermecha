"""Sample the project's forward locomotion cycle, retaining UE component space."""

from pathlib import Path
import unreal as u, json

ae = u.AnimPoseExtensions
source = "/Game/Characters/Mannequins/Anims/Unarmed/Walk/MF_Unarmed_Walk_Fwd"
a = u.load_asset(source)
assert a
samples = {}
for frame in range(121):
    pose = ae.get_anim_pose_at_time(
        a, frame * a.get_play_length() / 120, u.AnimPoseEvaluationOptions()
    )
    for n in ["pelvis", "spine_05", "head"] + [
        s + "_" + side
        for side in "lr"
        for s in ("thigh", "upperarm", "lowerarm", "hand", "foot", "ball", "calf")
    ]:
        v = ae.get_bone_pose(pose, n, u.AnimPoseSpaces.WORLD)
        samples.setdefault(n, []).append(
            [round(getattr(v.translation, c), 5) for c in "xyz"]
        )
Path(__file__).with_name("Stride.json").write_text(
    json.dumps(dict(clip=source, length=a.get_play_length(), joints=samples))
)
print("HOME_READY", source, a.get_play_length())
