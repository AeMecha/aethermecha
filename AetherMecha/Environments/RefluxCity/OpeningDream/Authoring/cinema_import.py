"""Import Jay's versioned close-up rig; retain and verify every established facial target and slot."""
import unreal as u,json
from pathlib import Path
S=Path(__file__).resolve().parents[1]/'Source'
B='/Game/AetherMecha/Environments/RefluxCity/OpeningDream'
E=u.EditorAssetLibrary;T=u.AssetToolsHelpers.get_asset_tools();L=u.MaterialEditingLibrary
source=E.load_asset('/Game/AetherMecha/Environments/BeachNight/Meshes/SK_Jay_BeachPortrait')
folder=B+'/Performance/JayCinema_v4';E.make_directory(folder);name='SK_Jay_OpeningCinema_v4'
u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
ui=u.FbxImportUI()
for k,v in dict(automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_SKELETAL_MESH,import_as_skeletal=True,import_mesh=True,import_animations=False,import_materials=False,import_textures=False,create_physics_asset=False,skeleton=source.skeleton).items():ui.set_editor_property(k,v)
d=ui.skeletal_mesh_import_data
for k,v in dict(import_morph_targets=True,normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS,threshold_position=.00001,morph_threshold_position=.00001).items():d.set_editor_property(k,v)
task=u.AssetImportTask();task.filename=str(S/(name+'.fbx'));task.destination_path=folder;task.destination_name=name;task.automated=True;task.replace_existing=True;task.options=ui;task.save=True
T.import_asset_tasks([task]);sk=E.load_asset(folder+'/'+name);assert sk and sk.skeleton==source.skeleton
old={str(s.material_slot_name):s.material_interface for s in source.materials}
allm=set(map(str,source.get_all_morph_target_names()));assert allm==set(map(str,sk.get_all_morph_target_names()))
material_folder=B+'/Performance/JayCinema_v2'
nailpath=material_folder+'/M_Jay_Fingernail';nail=E.load_asset(nailpath) if E.does_asset_exist(nailpath) else T.create_asset('M_Jay_Fingernail',folder,u.Material,u.MaterialFactoryNew())
L.delete_all_material_expressions(nail)
for cls,prop,val in [(u.MaterialExpressionConstant3Vector,'BASE_COLOR',u.LinearColor(.60,.359,.299,1)),(u.MaterialExpressionConstant,'ROUGHNESS',.48),(u.MaterialExpressionConstant,'SPECULAR',.28)]:
 e=L.create_material_expression(nail,cls);e.set_editor_property('constant' if isinstance(val,u.LinearColor) else 'r',val);L.connect_material_property(e,'',getattr(u.MaterialProperty,'MP_'+prop))
nail.set_editor_property('two_sided',True);nail.set_editor_property('used_with_skeletal_mesh',True);L.recompile_material(nail);E.save_loaded_asset(nail,False)
values={'Skin':(.60,.25),'Face':(.61,.25),'Hair':(.58,.18),'Lock':(.58,.18),'Cotton':(.84,.17),'CrewRib':(.84,.16),'WashedDenim':(.79,.20),'Canvas':(.83,.17),'Iris':(.35,.32),'Sclera':(.55,.22),'EyeRim':(.50,.23),'Mouth':(.55,.23),'Brows':(.80,.13),'Lashes':(.79,.14)}
materials=sk.materials;report={}
for i,slot in enumerate(materials):
 n=str(slot.material_slot_name);key=n.removeprefix('JayPre_')
 if n not in old:assert key=='Nails',n;mat=nail
 else:
  mat=old[n]
  if key in values:
   mi=material_folder+'/MI_DreamJay_'+key
   mat=E.load_asset(mi) if E.does_asset_exist(mi) else E.duplicate_asset(mat.get_path_name().split('.')[0],mi)
   for param,v in zip(('Roughness','Specular'),values[key]):L.set_material_instance_scalar_parameter_value(mat,param,v)
   if key in ('Cotton','CrewRib','WashedDenim'):L.set_material_instance_scalar_parameter_value(mat,'NormalStrength',.30 if key!='WashedDenim' else .40)
   L.update_material_instance(mat);E.save_loaded_asset(mat,False)
 slot.material_interface=mat;materials[i]=slot;report[n]=mat.get_name()
sk.set_editor_property('materials',materials);E.save_loaded_asset(sk,False)
tool=u.get_editor_subsystem(u.SkeletalMeshEditorSubsystem)
info=dict(mesh=sk.get_path_name(),source_mesh=source.get_path_name(),skeleton=source.skeleton.get_path_name(),lod0_vertices_before=tool.get_num_verts(source,0),lod0_vertices_after=tool.get_num_verts(sk,0),morph_targets=len(allm),slots=report)
(S/'Jay_cinema_mesh.json').write_text(json.dumps(info,indent=2));print('CINEMA_MESH_READY',info['lod0_vertices_before'],info['lod0_vertices_after'],len(allm))
