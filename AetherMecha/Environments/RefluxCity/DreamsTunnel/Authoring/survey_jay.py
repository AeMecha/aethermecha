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


mesh = u.load_asset('/Game/AetherMecha/Characters/Jay/ReferenceEdition/SK_Jay_Reference')
ref = reference(mesh)
anim = u.load_asset('/Game/AetherMecha/Characters/Jay/ReferenceEdition/A_Jay_Reference_Scene01')
pose=u.AnimPoseExtensions.get_anim_pose_at_time(anim,0.1,u.AnimPoseEvaluationOptions())
base={k:pack(u.AnimPoseExtensions.get_bone_pose(pose,k,u.AnimPoseSpaces.LOCAL)) for k in ref}
(D/'Source/joints.json').write_text(json.dumps(dict(ref=ref,base=base)))
print('JAY_JOINTS', len(ref))
