import unreal as u
from pathlib import Path
E=u.EditorAssetLibrary;L=u.MaterialEditingLibrary;tools=u.AssetToolsHelpers.get_asset_tools()
dest='/Game/AetherMecha/Cinematics/DistantSoul';base='/Game/AetherMecha/Environments/RefluxCity/DreamsTunnel/Materials/M_DT_';src=Path(__file__).resolve().parents[1]/'Source'
mats={n:E.load_asset(base+n) for n in ['Iron','Brass','Oxide']}
for n,color in [('Amethyst',(.88,.095,3.5)),('Amber',(4.,1.32,.19))]:
 path=dest+'/M_DS_'+n
 m=E.load_asset(path) if E.does_asset_exist(path) else tools.create_asset('M_DS_'+n,dest,u.Material,u.MaterialFactoryNew())
 L.delete_all_material_expressions(m);m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
 tint=L.create_material_expression(m,u.MaterialExpressionConstant3Vector,-220,0);tint.constant=u.LinearColor(*color,1)
 L.connect_material_property(tint,'',u.MaterialProperty.MP_EMISSIVE_COLOR);L.recompile_material(m);E.save_loaded_asset(m,False);mats[n]=m
u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
ui=u.FbxImportUI()
for k,v in dict(automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH,import_mesh=True,import_as_skeletal=False,import_materials=False,import_textures=False).items():ui.set_editor_property(k,v)
for k,v in dict(combine_meshes=True,auto_generate_collision=False,generate_lightmap_u_vs=False,normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS).items():ui.static_mesh_import_data.set_editor_property(k,v)
task=u.AssetImportTask();task.filename=str(src/'SM_DS_Threshold.fbx');task.destination_path=dest;task.automated=True;task.replace_existing=True;task.save=True;task.options=ui
tools.import_asset_tasks([task]);mesh=E.load_asset(dest+'/SM_DS_Threshold')
for i,slot in enumerate(mesh.get_editor_property('static_materials')):mesh.set_material(i,mats[str(slot.material_slot_name).split('.')[0]])
assert E.save_loaded_asset(mesh,False);print('DUET_THRESHOLD',mesh.get_bounding_box())
