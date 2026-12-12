"""Recover the original VRoid lid shapes into performance copies of all Ruby dance meshes."""
from pathlib import Path
import sys,json,unreal as u
root=Path(__file__).resolve().parents[2]
sys.path.insert(0,'/mnt/MECHA/UnrealCache/AetherMecha/ProjectionPython')
sys.path.insert(0,str(Path(__file__).parent))
import numpy as np
from blink_source import eye_deltas
from performance_boots import restore_footwear
B='/Game/AetherMecha/Cinematics/RefluxCity/SensualPrime/Cast/Eyelids/'
E=u.EditorAssetLibrary;g=u.GeometryScript_AssetUtils;q=u.GeometryScript_MeshQueries
world=u.get_editor_subsystem(u.LevelEditorSubsystem)
world.load_level('/Game/AetherMecha/Environments/RefluxCity/TheRuby/L_RefluxCity_TheRuby')
scene=u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()
sources={a.skeletal_mesh_component.skeletal_mesh_asset for a in scene if a.get_actor_label().startswith(('Floor dancer','Hologram - Unit','Gallery patron','DJ - house'))}
report={}
for src in sorted(sources,key=lambda x:x.get_name()):
 name=src.get_name();asset=B+name
 dst=E.load_asset(asset) if E.does_asset_exist(asset) else E.duplicate_asset(src.get_path_name().split('.')[0],asset)
 m=u.DynamicMesh();_,ok=g.copy_mesh_from_skeletal_mesh(src,m,u.GeometryScriptCopyMeshFromAssetOptions(),u.GeometryScriptMeshReadLOD())
 assert ok==u.GeometryScriptOutcomePins.SUCCESS
 def geometry(mesh):
  p=np.array([v.to_tuple() for v in q.get_all_vertex_positions(mesh,False)[1].convert_vector_list_to_array()])
  t=np.array([v.to_tuple() for v in q.get_all_triangle_indices(mesh,False)[1].convert_triangle_list_to_array()])
  slots=np.array(u.GeometryScript_Materials.get_all_triangle_material_i_ds(mesh)[1].convert_index_list_to_array())
  return p,t,slots
 p,t,slots=geometry(m);boot=None
 if not name.startswith('SK_Ruby_'):
  boot=restore_footwear(m,name[3:],root,p,t,slots)
  opts=u.GeometryScriptCopyMeshToAssetOptions();opts.set_editor_property('enable_recompute_tangents',True)
  _,ok=g.copy_mesh_to_skeletal_mesh(m,dst,opts,u.GeometryScriptMeshWriteLOD())
  assert ok==u.GeometryScriptOutcomePins.SUCCESS,name
  m=u.DynamicMesh()
  _,ok=g.copy_mesh_from_skeletal_mesh(dst,m,u.GeometryScriptCopyMeshFromAssetOptions(),u.GeometryScriptMeshReadLOD())
  assert ok==u.GeometryScriptOutcomePins.SUCCESS
  p,t,slots=geometry(m)
 deltas=eye_deltas(name.removeprefix('SK_'),p,t,slots,root)
 ids=np.flatnonzero(np.linalg.norm(deltas,axis=1)>.0001)
 for i in ids:
  assert u.GeometryScript_MeshEdits.set_vertex_position(m,int(i),u.Vector(*(p[i]+deltas[i])),True)[-1]
 opt=u.GeometryScriptCopyMorphTargetToAssetOptions();opt.set_editor_property('overwrite_existing_target',True)
 _,ok=g.copy_morph_target_to_skeletal_mesh(m,dst,'RubyBlink',opt,u.GeometryScriptMeshWriteLOD())
 assert ok==u.GeometryScriptOutcomePins.SUCCESS,(name,ok)
 assert 'RubyBlink' in list(map(str,dst.get_all_morph_target_names())),name
 assert E.save_loaded_asset(dst,False)
 report[name]={'moved_vertices':len(ids),'max_travel_cm':round(float(np.linalg.norm(deltas[ids],axis=1).max()),3)}
 if boot:report[name]['boots']=boot
 print('EYELIDS',name,report[name])
(root/'SensualPrime/Source/blink_shapes.json').write_text(json.dumps(report,indent=2)+'\n')
