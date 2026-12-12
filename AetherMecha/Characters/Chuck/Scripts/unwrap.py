import bpy,addon_utils,numpy as np, json
bpy.ops.wm.read_factory_settings(use_empty=True);addon_utils.enable('bl_ext.user_default.vrm',default_set=True);bpy.ops.import_scene.vrm(filepath='/mnt/MECHA/AetherMecha/Characters/Jay/ReferenceEdition/Base/HairSample_Male.vrm')
for o in bpy.context.scene.objects:
 if o.type!='MESH':continue
 print('OBJ',o.name,[(i,m.name) for i,m in enumerate(o.data.materials)])
 for k,m in enumerate(o.data.materials):
  ids={i for p in o.data.polygons if p.material_index==k for i in p.vertices};v=np.array([list(o.matrix_world@o.data.vertices[i].co) for i in ids]); print('BOUND',m.name,np.round(v.min(0),3),np.round(v.max(0),3))
 if o.name in ('Face','Body'):
  o.data.calc_loop_triangles();uv=o.data.uv_layers.active
  rows=[(list(o.matrix_world@o.data.vertices[i].co),list(uv.data[l].uv)) for t in o.data.loop_triangles if t.material_index==(5 if o.name=='Face' else 0) for i,l in zip(t.vertices,t.loops)]
  np.savez('/tmp/rubyprime/'+o.name+'uv.npz',xyz=np.array([r[0] for r in rows]),uv=np.array([r[1] for r in rows]))
print('SHAPES',[k.name for k in bpy.data.objects['Face'].data.shape_keys.key_blocks])
