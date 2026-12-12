from pathlib import Path
import json,unreal as u
D=Path(__file__).resolve().parents[1]/'Source'
for i in range(1,5):
 n='Sample'+str(i);m=u.load_asset('/Game/AetherMecha/Characters/TheRuby/AnimeCast/VRoid/'+n+'/SK_'+n);pose=u.AnimPoseExtensions.get_reference_pose(m.skeleton);c=u.new_object(u.SkeletalMeshComponent);c.set_skeletal_mesh_asset(m);out={}
 for b in u.AnimPoseExtensions.get_bone_names(pose):
  def sample(space):
   t=u.AnimPoseExtensions.get_bone_pose(pose,b,space);return [*t.translation.to_tuple(),t.rotation.x,t.rotation.y,t.rotation.z,t.rotation.w]
  out[str(b)]=[str(c.get_parent_bone(b)),sample(u.AnimPoseSpaces.LOCAL),sample(u.AnimPoseSpaces.WORLD)]
 (D/(n+'Bind.json')).write_text(json.dumps(out))
