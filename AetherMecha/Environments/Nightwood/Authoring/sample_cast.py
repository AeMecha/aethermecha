import unreal as u, json
from pathlib import Path

D = Path(__file__).resolve().parents[1]
src = '/Game/AetherMecha/Characters/TheRuby/AnimeCast/VRoid/HairSample'


def vec(v):
    return [v.x, v.y, v.z]


def pack(t):
    return [*vec(t.translation), *vec(t.rotation), t.rotation.w]


def reference(mesh):
    a = u.get_editor_subsystem(u.EditorActorSubsystem).spawn_actor_from_class(u.SkeletalMeshActor,
                                                                              u.Vector(),
                                                                              transient=True)
    c = a.skeletal_mesh_component
    c.set_skeletal_mesh_asset(mesh)
    return {
        str(n): [
            str(c.get_parent_bone(n)),
            pack(c.get_socket_transform(n, u.RelativeTransformSpace.RTS_PARENT_BONE_SPACE)),
            pack(c.get_socket_transform(n, u.RelativeTransformSpace.RTS_COMPONENT))
        ]
        for n in [c.get_bone_name(i) for i in range(c.get_num_bones())]
    }


s_ref = reference(u.load_asset(src + '/SK_HairSample'))
t_ref = reference(u.load_asset('/Game/AetherMecha/Characters/Lhaeira/SK_Lhaeira'))
print('REF', [k for k in s_ref][:20])
lib = u.AnimPoseExtensions
op = u.AnimPoseEvaluationOptions()
out = {}
for clip in ['affective0', 'affective1', 'cool0', 'cool1']:
    seq = u.load_asset(src + '/Dances/A_f_dancing_' + clip)
    dur = seq.get_play_length()
    times = [min(j / 24, dur) for j in range(round(dur * 24) + 1)]
    names = [
        k for k in s_ref
        if k in t_ref and (k.startswith('J_Bip_') or k == 'Root') and not k.endswith('_end')
    ]
    data = {k: [] for k in names}
    for t in times:
        pose = lib.get_anim_pose_at_time(seq, t, op)
        for k in names:
            data[k].append(pack(lib.get_bone_pose(pose, k, u.AnimPoseSpaces.LOCAL)))
    out[clip] = data
    print('SAMPLED', clip, dur, len(names))
(D / 'Source/cast_motion.json').write_text(
    json.dumps(dict(source=s_ref, target=t_ref, clips=out), separators=(',', ':')))
