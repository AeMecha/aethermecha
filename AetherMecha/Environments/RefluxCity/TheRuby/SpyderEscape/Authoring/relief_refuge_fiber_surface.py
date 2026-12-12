"""Extract the fitted hair surface and skeletal influences in native performance space using Blender."""
import bpy,numpy as np,sys,json
from pathlib import Path
who,dump=sys.argv[sys.argv.index('--')+1:]
assert who in ('Sera','Wren')
d=Path(__file__).resolve().parents[1]/'Source/Relief'
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=str(d/f'SK_LockNine_{who}.fbx'),use_anim=False)
arm=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
rig=json.loads((d/('VR_Sample3.json' if who=='Sera' else 'VR_Sample2.json')).read_text())
common=[n for n in rig if n.startswith('J_Bip_') and n in arm.data.bones]
a=np.array([list(arm.matrix_world@arm.data.bones[n].head_local) for n in common]);b=np.array([rig[n][2][:3] for n in common]);a0=a.mean(0);b0=b.mean(0)
u,s,v=np.linalg.svd((a-a0).T@(b-b0));m=(u@v)*(s.sum()/((a-a0)**2).sum());print('Bind fit max cm',np.linalg.norm((a-a0)@m+b0-b,axis=1).max(),flush=True)
names=list(rig);pn=[];ix=[];wt=[];faces=[];mats=[];uvs=[]
for o in bpy.context.scene.objects:
 if o.type!='MESH':continue
 o.data.calc_loop_triangles();start=len(pn)
 for vtx in o.data.vertices:
  weights=sorted([(g.weight,names.index(o.vertex_groups[g.group].name)) for g in vtx.groups if o.vertex_groups[g.group].name in rig and g.weight>.0001],reverse=True)[:4]
  if not weights:weights=[(1.,0)]
  weights+= [(0,0)]*(4-len(weights));vals,ids=zip(*weights);wt.append(np.array(vals)/sum(vals));ix.append(ids);pn.append((np.array(o.matrix_world@vtx.co)-a0)@m+b0)
 uv=o.data.uv_layers.active
 for tri in o.data.loop_triangles:
  mat=int(o.material_slots[tri.material_index].name.split('_')[-1].split('.')[0])
  if mat not in (12,13,14,15,17):continue
  mats.append(mat);faces.append([start+i for i in tri.vertices]);uvs.append([tuple(uv.data[j].uv) for j in tri.loops])
np.savez_compressed(dump,uv=uvs,mat=mats,names=names,v=pn,weights=wt,idx=ix,faces=faces)

