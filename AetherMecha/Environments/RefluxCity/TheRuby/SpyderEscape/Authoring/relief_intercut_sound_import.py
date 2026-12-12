import unreal as u
from pathlib import Path
D='/Game/AetherMecha/Cinematics/RefluxCity/SpyderEscape/Relief';path=Path(__file__).resolve().parents[1]/'Source/Relief/Intercuts.wav'
t=u.AssetImportTask();t.filename=str(path);t.destination_name='SW_Rail_Intercuts';t.destination_path=D;t.automated=t.save=t.replace_existing=True
u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t]);o=u.EditorAssetLibrary.load_asset(D+'/SW_Rail_Intercuts');assert o and o.duration>15
o.set_sound_asset_compression_type(u.SoundAssetCompressionType.PCM);o.set_editor_property('loading_behavior',u.SoundWaveLoadingBehavior.FORCE_INLINE);assert u.EditorAssetLibrary.save_loaded_asset(o,False)
print('EX47 SUCCESS')
