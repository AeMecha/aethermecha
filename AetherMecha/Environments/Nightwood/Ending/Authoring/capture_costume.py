from pathlib import Path
import os
import sys,unreal as u
sys.path.insert(0,'/mnt/MECHA/UnrealCache/AetherMecha/ProjectionPython')
import numpy as np
base='/Game/AetherMecha/Environments/Nightwood/Ending/Performance/'
sk=u.load_asset(base+'SK_Lhaeira_MoonTide')
anim=u.load_asset(base+'A_Lhaeira_Littoral')
a=u.AnimPoseExtensions
ref=a.get_reference_pose(sk.skeleton)
m=u.DynamicMesh()
_,ok=u.GeometryScript_AssetUtils.copy_mesh_from_skeletal_mesh(sk,m,u.GeometryScriptCopyMeshFromAssetOptions(),u.GeometryScriptMeshReadLOD());assert ok==u.GeometryScriptOutcomePins.SUCCESS
Q=u.GeometryScript_MeshQueries
v=np.asarray([j.to_tuple() for j in Q.get_all_vertex_positions(m,False)[1].convert_vector_list_to_array()])
tri=np.asarray([j.to_tuple() for j in Q.get_all_triangle_indices(m,False)[1].convert_triangle_list_to_array()])
mi=np.asarray(u.GeometryScript_Materials.get_all_triangle_material_i_ds(m)[1].convert_index_list_to_array())
slots=[str(item.material_slot_name) for item in sk.materials]
bones={b.index:str(b.name) for b in m.get_all_bones_info()[1]}
print('MATERIALS',[(s,tri[mi==i].shape[0], v[tri[mi==i]].min((0,1)).round(1).tolist(),v[tri[mi==i]].max((0,1)).round(1).tolist()) for i,s in enumerate(slots) if (mi==i).any()])
wtidx=np.zeros((len(v),8),int);wt=np.zeros((len(v),8)); 
for i in range(len(v)):
 _,weights,ok=m.get_vertex_bone_weights(i)
 for j,w in enumerate(weights):
  if j<8: wtidx[i,j]=w.bone_index;wt[i,j]=w.weight
def pack(t):
 return [*t.translation.to_tuple(),*t.rotation.to_tuple(),*t.scale3d.to_tuple()]
names=list(dict(sorted(bones.items())).values());assert sorted(bones)==list(range(len(names)))
bind=np.array([pack(a.get_bone_pose(ref,n,u.AnimPoseSpaces.WORLD)) for n in names])
print('REF',[(n,bind[names.index(n)].round(2).tolist()) for n in ['J_Bip_C_Head','J_Bip_L_Shoulder','J_Bip_L_UpperArm']])
hot=np.unique(wtidx[(v[:,2]>37)&(v[:,2]<180)][wt[(v[:,2]>37)&(v[:,2]<180)]>.0001])
op=u.AnimPoseEvaluationOptions()
frames=np.unique(np.r_[np.arange(0,8476,3),8475]);poses=np.zeros((len(frames),len(names),10),dtype=np.float32)
for i,f in enumerate(frames):
 pose=a.get_anim_pose_at_time(anim,float(f)/24,op)
 for j in hot:poses[i,j]=pack(a.get_bone_pose(pose,names[j],u.AnimPoseSpaces.WORLD))
np.savez(Path(os.environ['DRAPE_WORK'])/'rig.npz',v=v,tri=tri,mi=mi,slots=slots,names=names,bind=bind,indices=wtidx,weights=wt,frames=frames,poses=poses)
print('COLLIDERS_CAPTURED')
