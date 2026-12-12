from pathlib import Path
import unreal as u,json
dest=Path(__file__).resolve().parents[1]/'Source'
mesh=u.load_asset('/Game/AetherMecha/Characters/Neoma/SK_Neoma')
pose=u.AnimPoseExtensions.get_reference_pose(mesh.skeleton);ref={}
c=u.new_object(u.SkeletalMeshComponent);c.set_skeletal_mesh_asset(mesh)
for b in u.AnimPoseExtensions.get_bone_names(pose):
    def sample(space):
        t=u.AnimPoseExtensions.get_bone_pose(pose,b,space)
        return [*t.translation.to_tuple(),t.rotation.x,t.rotation.y,t.rotation.z,t.rotation.w,*t.scale3d.to_tuple()]
    ref[str(b)]=[str(c.get_parent_bone(b)),sample(u.AnimPoseSpaces.LOCAL),sample(u.AnimPoseSpaces.WORLD)]
(dest/'Neoma_Transit_bind.json').write_text(json.dumps(ref))
print('NEOMA BIND READY')

