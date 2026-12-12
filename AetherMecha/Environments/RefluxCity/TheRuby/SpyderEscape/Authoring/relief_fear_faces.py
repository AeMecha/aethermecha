"""Transfer the five original VRoid expression deltas onto each cast member's existing atlas mesh."""
import bpy,struct,json
import numpy as np
from pathlib import Path
from mathutils.kdtree import KDTree
root=Path(__file__).resolve().parents[2]/'VRoidCast';dst=Path(__file__).resolve().parents[1]/'Source/Relief'
expressions=['ALL_Surprised','EYE_Surprised','BRW_Sorrow','MTH_A','MTH_Down','EYE_Close']
def faces(path):
 data=path.read_bytes();n=struct.unpack_from('<I',data,12)[0];g=json.loads(data[20:20+n]);buf=data[28+n:]
 def read(view,typ,count,dim,offset=0):
  return np.frombuffer(buf,dtype=typ,count=count*dim,offset=g['bufferViews'][view].get('byteOffset',0)+offset).reshape(count,dim).copy()
 def acc(index):
  a=g['accessors'][index];ct=a['count'];dim=3 if a['type']=='VEC3' else 1;dt={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
  v=read(a['bufferView'],dt,ct,dim,a.get('byteOffset',0)) if 'bufferView' in a else np.zeros((ct,dim),dtype=dt)
  if 'sparse' in a:
   sp=a['sparse'];i=sp['indices'];val=sp['values'];ix=read(i['bufferView'],{5121:'u1',5123:'<u2',5125:'<u4'}[i['componentType']],sp['count'],1,i.get('byteOffset',0)).ravel()
   v[ix]=read(val['bufferView'],dt,sp['count'],dim,val.get('byteOffset',0))
  return v
 rows=[]
 for m in g['meshes']:
  for p in m['primitives']:
   names=p.get('extras',{}).get('targetNames',[]);ids=[next((i for i,s in enumerate(names) if s.endswith(ex)),None) for ex in expressions]
   if any(i is None for i in ids):continue
   ix=np.unique(acc(p['indices']));pos=acc(p['attributes']['POSITION'])[ix];dv=[acc(p['targets'][i]['POSITION'])[ix] for i in ids];rows.append(np.stack([pos,*dv],axis=1))
 return np.concatenate(rows)[:,:,[0,2,1]]
for name in ('Sample3','Sample1','Sample2','Sample4','HairSample'):
 bpy.ops.wm.read_factory_settings(use_empty=True);src=root/name
 bpy.ops.import_scene.fbx(filepath=str(src/('SK_'+name+'.fbx')),use_custom_normals=True)
 ob=next(o for o in bpy.context.selected_objects if o.type=='MESH');points=np.array([p.co[:] for p in ob.data.vertices]);raw=faces(src/(name+'.vrm'))
 # The source atlas exporter mirrors the depth axis when mapping from VRM to Blender.
 candidates=[]
 for flipx in (1,-1):
  for flipy in (1,-1):
   a=raw*np.array([flipx,flipy,1]);kd=KDTree(len(a))
   for j,row in enumerate(a):kd.insert(row[0],j)
   kd.balance();lookup=[kd.find(x) for x in points];dist=np.array([e[2] for e in lookup]);ix=np.array([e[1] for e in lookup]);candidates.append(((dist<1e-5).sum(),a,ix,dist))
 matched,a,ix,dist=max(candidates,key=lambda row:row[0]);assert matched>800,(name,matched);ob.shape_key_add(name='Basis')
 for i,ex in enumerate(expressions):
  delta=a[ix,i+1].copy();delta[dist>=1e-5]=0
  assert (np.linalg.norm(delta,axis=1)>1e-5).sum()>10,(name,ex)
  k=ob.shape_key_add(name=ex);k.data.foreach_set('co',(points+delta).astype('f4').ravel())
 bpy.ops.export_scene.fbx(filepath=str(dst/('SK_Evac_'+name+'.fbx')),use_selection=True,object_types={'MESH','ARMATURE'},bake_anim=False,add_leaf_bones=False,use_mesh_modifiers=False,mesh_smooth_type='FACE',axis_forward='-Y',axis_up='Z')
 print('FEAR',name,matched,flush=True)

