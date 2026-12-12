import unreal as u
from pathlib import Path
D=Path(__file__).resolve().parents[1]/'Source/Relief';dst='/Game/AetherMecha/Cinematics/RefluxCity/SpyderEscape/Relief'
E=u.EditorAssetLibrary;T=u.AssetToolsHelpers.get_asset_tools()
task=u.AssetImportTask();task.filename=str(D/'OverheadDry.wav');task.destination_name='SW_Rail_Ceiling';task.destination_path=dst;task.automated=task.save=task.replace_existing=True;T.import_asset_tasks([task])
o=E.load_asset(dst+'/SW_Rail_Ceiling');assert o and abs(o.duration-2.25)<.002;o.set_sound_asset_compression_type(u.SoundAssetCompressionType.PCM);o.set_editor_property('loading_behavior',u.SoundWaveLoadingBehavior.FORCE_INLINE)
path=dst+'/ATT_Rail_ServiceDuct'
atten=E.load_asset(path) if E.does_asset_exist(path) else T.create_asset('ATT_Rail_ServiceDuct',dst,u.SoundAttenuation,u.SoundAttenuationFactory())
cfg=atten.get_editor_property('attenuation');cfg.set_editor_property('attenuation_shape_extents',u.Vector(250,0,0));cfg.set_editor_property('falloff_distance',500.);cfg.set_editor_property('spatialize',True);atten.set_editor_property('attenuation',cfg)
o.set_editor_property('attenuation_settings',atten)
assert E.save_loaded_asset(atten,False);assert E.save_loaded_asset(o,False);print('EX47 SUCCESS')
