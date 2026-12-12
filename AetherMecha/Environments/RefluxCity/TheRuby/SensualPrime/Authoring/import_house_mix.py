from pathlib import Path
import sys,json,unreal as u
sys.path.insert(0,str(Path(__file__).resolve().parent))
from import_duets import import_performance
D=Path(__file__).resolve().parents[1]/'Source/HouseMotion';base='/Game/AetherMecha/Cinematics/RefluxCity/SensualPrime'
cast=json.loads((D/'edit.json').read_text())['cast']
for name in sorted(set(cast.values())):import_performance(D/(name+'.json.gz'))
task=u.AssetImportTask();task.filename=str(D/'RadioShutdown.wav');task.destination_path=base+'/Audio';task.destination_name='SW_RadioShutdown'
task.replace_existing=task.automated=task.save=True;u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
wave=u.EditorAssetLibrary.load_asset(base+'/Audio/SW_RadioShutdown');wave.set_editor_property('loading_behavior',u.SoundWaveLoadingBehavior.FORCE_INLINE)
wave.set_sound_asset_compression_type(u.SoundAssetCompressionType.PCM);assert abs(wave.duration-4.48)<.001 and u.EditorAssetLibrary.save_loaded_asset(wave,False)
print('HOUSE_MIX_ASSETS',len(set(cast.values())),wave.duration)
