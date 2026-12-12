"""Import the macro speaker and its short pre-speech pickup into The Ruby."""
from pathlib import Path
import unreal as u
base='/Game/AetherMecha/Cinematics/RefluxCity/SensualPrime'
src=Path(__file__).resolve().parents[1]/'Source/HouseMotion'
assets=u.EditorAssetLibrary
tools=u.AssetToolsHelpers.get_asset_tools()
u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
ui=u.FbxImportUI()
for key,val in dict(automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH,import_as_skeletal=False,import_mesh=True,import_materials=False,import_textures=False).items():
    ui.set_editor_property(key,val)
for file,name,folder in [('SM_HousePADriver.fbx','SM_HousePADriver','Booth'),('PAPickup.wav','SW_PAPickup','Audio')]:
    task=u.AssetImportTask()
    task.filename=str(src/file)
    task.destination_name=name
    task.destination_path=base+'/'+folder
    task.replace_existing=task.automated=task.save=True
    if folder=='Booth':task.options=ui
    tools.import_asset_tasks([task])
    asset=assets.load_asset(base+'/'+folder+'/'+name)
    if folder=='Booth':
        for i,slot in enumerate(asset.static_materials):
            mat=assets.load_asset(base+'/Booth/MI_Deck_'+str(slot.material_slot_name))
            assert mat,slot.material_slot_name
            asset.set_material(i,mat)
    else:
        asset.set_editor_property('loading_behavior',u.SoundWaveLoadingBehavior.FORCE_INLINE)
        asset.set_sound_asset_compression_type(u.SoundAssetCompressionType.PCM)
        assert abs(asset.duration-3.)<.001
    assert assets.save_loaded_asset(asset,False)
print('PA_MACRO_ASSETS_READY')
