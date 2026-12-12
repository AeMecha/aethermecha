import unreal as u
from pathlib import Path
D=Path(__file__).resolve().parents[1]/'Source/Relief';dst='/Game/AetherMecha/Cinematics/RefluxCity/SpyderEscape/Relief';T=u.AssetToolsHelpers.get_asset_tools();E=u.EditorAssetLibrary
for n in ['Exchange','Pack','Panic','Fire','Rotary','Charge','Discharge','Radio','Distress','Score','Overheat','Reactor']:
 t=u.AssetImportTask();t.filename=str(D/(n+'.wav'));t.destination_name='SW_Line_'+n;t.destination_path=dst;t.automated=t.save=t.replace_existing=True
 T.import_asset_tasks([t]);o=E.load_asset(dst+'/SW_Line_'+n);assert o;o.set_editor_property('loading_behavior',u.SoundWaveLoadingBehavior.FORCE_INLINE);o.set_sound_asset_compression_type(u.SoundAssetCompressionType.PCM);E.save_loaded_asset(o,False)
print('EX47 SUCCESS')
