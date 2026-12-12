import unreal as u
from pathlib import Path
D=Path(__file__).resolve().parents[1]/'Source/Relief';dst='/Game/AetherMecha/Cinematics/RefluxCity/SpyderEscape/Relief';E=u.EditorAssetLibrary;T=u.AssetToolsHelpers.get_asset_tools()
p='/Game/AetherMecha/Characters/TheRuby/AnimeCast/VRoid/Sample3/SK_Sample3';old=u.load_asset(p)
u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
op=u.FbxImportUI();op.automated_import_should_detect_type=False;op.mesh_type_to_import=u.FBXImportType.FBXIT_SKELETAL_MESH;op.import_as_skeletal=True;op.import_materials=False;op.import_textures=False;op.import_animations=False;op.create_physics_asset=False;op.skeleton=old.skeleton
sd=op.skeletal_mesh_import_data;sd.set_editor_property('import_morph_targets',True);sd.set_editor_property('normal_import_method',u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
src=old.get_editor_property('asset_import_data')
for k in ['convert_scene','force_front_x_axis','convert_scene_unit','import_uniform_scale','import_rotation','import_translation']:
 try:sd.set_editor_property(k,src.get_editor_property(k))
 except Exception:pass
n='SK_LockNine_Watch';task=u.AssetImportTask();task.filename=str(D/(n+'.fbx'));task.destination_path=dst;task.destination_name=n;task.automated=task.replace_existing=task.save=True;task.options=op;T.import_asset_tasks([task]);new=u.load_asset(dst+'/'+n);assert new and new.skeleton==old.skeleton
materials={str(m.material_slot_name):m.material_interface for m in old.materials};slots=list(new.materials)
for slot,asset in {'FieldWeave':'M_Runner_Coal','FieldLeather':'M_Runner_Leather','FieldPlate':'M_Arc_Graphite','FieldDark':'M_Arc_Carbon','FieldSteel':'M_Arc_Alloy','FieldRed':'M_Line_WatchRed'}.items():
 folder=dst if not asset.startswith('M_Runner') else dst.rsplit('/',1)[0]+'/Set'
 material=E.load_asset(folder+'/'+asset);materials[slot]=material
 for usage in (u.MaterialUsage.MATUSAGE_SKELETAL_MESH,u.MaterialUsage.MATUSAGE_MORPH_TARGETS):
  u.MaterialEditingLibrary.set_material_usage(material,usage)
 u.MaterialEditingLibrary.recompile_material(material);E.save_loaded_asset(material,False)
for m in slots:
 name=str(m.imported_material_slot_name) if hasattr(m,'imported_material_slot_name') else str(m.material_slot_name)
 m.material_interface=materials[name];assert m.material_interface,name
new.set_editor_property('materials',slots);assert E.save_loaded_asset(new,False)
print('FACEVERIFY',new.get_bounds(),old.get_bounds(),list(map(str,new.get_all_morph_target_names())));assert len(new.get_all_morph_target_names())==4
print('EX47 SUCCESS')

