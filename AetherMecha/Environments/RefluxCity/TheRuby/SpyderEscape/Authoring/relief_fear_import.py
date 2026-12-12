import unreal as u
from pathlib import Path
D=Path(__file__).resolve().parents[1]/'Source/Relief';dst='/Game/AetherMecha/Cinematics/RefluxCity/SpyderEscape/Relief';base='/Game/AetherMecha/Characters/TheRuby/AnimeCast/VRoid'
E=u.EditorAssetLibrary;T=u.AssetToolsHelpers.get_asset_tools()
u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
for name in ('Sample3','Sample1','Sample2','Sample4','HairSample'):
 prev=u.load_asset(base+'/'+name+'/SK_'+name);target='SK_Evac_'+name
 op=u.FbxImportUI();op.automated_import_should_detect_type=False;op.mesh_type_to_import=u.FBXImportType.FBXIT_SKELETAL_MESH;op.import_as_skeletal=True;op.import_materials=False;op.import_textures=False;op.import_animations=False;op.create_physics_asset=False;op.skeleton=prev.skeleton
 sd=op.skeletal_mesh_import_data;sd.set_editor_property('import_morph_targets',True);sd.set_editor_property('normal_import_method',u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
 t=u.AssetImportTask();t.filename=str(D/(target+'.fbx'));t.destination_name=target;t.destination_path=dst;t.replace_existing=t.automated=t.save=True;t.options=op;T.import_asset_tasks([t])
 new=u.load_asset(dst+'/'+target);assert new and new.skeleton==prev.skeleton
 assert len(new.materials)==len(prev.materials);new.set_editor_property('materials',prev.materials);assert E.save_loaded_asset(new,False)
 print('EXPRESSIONS',name,new.get_all_morph_target_names());assert len(new.get_all_morph_target_names())>=6
print('EX47 SUCCESS')

