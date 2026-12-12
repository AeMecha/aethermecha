import unreal as u
from pathlib import Path
src=Path(__file__).resolve().parents[1]/'Source';dest='/Game/AetherMecha/Cinematics/DistantSoul/Undergrowth';E=u.EditorAssetLibrary
m='/Game/AetherMecha/Environments/RefluxCity/DreamsTunnel/Materials/M_DT_'
mats={k:m+k for k in ('Concrete','Paving','Iron','Oxide','Brass')}
mats.update(Amethyst='/Game/AetherMecha/Cinematics/DistantSoul/M_DS_Amethyst',Bark='/Game/AetherMecha/Environments/Nightwood/Materials/MI_NW_GladeBark',Sap='/Game/AetherMecha/Environments/Nightwood/Materials/M_NW_Ultraviolet')
u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
for name in ('SM_DS_PumpArcade','SM_DS_RetainingWall','SM_DS_RootCrown'):
 ui=u.FbxImportUI()
 for k,v in dict(automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH,import_mesh=True,import_as_skeletal=False,import_materials=False,import_textures=False).items():ui.set_editor_property(k,v)
 for k,v in dict(combine_meshes=True,auto_generate_collision=False,generate_lightmap_u_vs=False,normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS).items():ui.static_mesh_import_data.set_editor_property(k,v)
 task=u.AssetImportTask();task.filename=str(src/(name+'.fbx'));task.destination_path=dest;task.automated=True;task.replace_existing=True;task.save=True;task.options=ui;u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);mesh=E.load_asset(dest+'/'+name)
 for i,slot in enumerate(mesh.get_editor_property('static_materials')):
  mat=E.load_asset(mats[str(slot.material_slot_name).split('.')[0]]);assert mat;mesh.set_material(i,mat)
 assert E.save_loaded_asset(mesh,False);print('RELIC',name,mesh.get_bounding_box())
