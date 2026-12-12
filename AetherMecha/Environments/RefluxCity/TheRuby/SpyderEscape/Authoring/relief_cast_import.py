"""Bind the baked performances to their native cast and import the six sample-aligned stems."""
import gzip,json
from pathlib import Path
import unreal as u
D=Path(__file__).resolve().parents[1]/'Source/Relief'
out='/Game/AetherMecha/Cinematics/RefluxCity/SpyderEscape/Relief';E=u.EditorAssetLibrary;T=u.AssetToolsHelpers.get_asset_tools()
for path in sorted([*D.glob('Resident[0-9].json.gz'),*D.glob('Keeper[0-9].json.gz')]):
 with gzip.open(path,'rt') as src:d=json.load(src)
 who=d['who'];name='A_Line_'+path.name.split('.')[0]
 src='/Game/AetherMecha/Characters/TheRuby/Rocketbox/Male_Adult_10/SK_Male_Adult_10' if who=='Keeper' else '/Game/AetherMecha/Characters/TheRuby/AnimeCast/'+('Miners/SK_Ruby_Miner_' if who in ('Ivo','Harlan') else 'SK_Ruby_')+who
 sk=u.load_asset(src);fac=u.AnimSequenceFactory();fac.target_skeleton=sk.skeleton;an=u.load_asset(out+'/'+name) if E.does_asset_exist(out+'/'+name) else T.create_asset(name,out,u.AnimSequence,fac)
 c=an.controller;c.open_bracket('Grounded exchange performance',False);c.remove_all_bone_tracks(False);c.set_frame_rate(u.FrameRate(120,1),False);c.set_number_of_frames(u.FrameNumber(120),False);c.set_frame_rate(u.FrameRate(24,1),False);c.set_number_of_frames(u.FrameNumber(d['total']-1),False)
 for bone,r in d['tracks'].items():
  c.add_bone_curve(bone,False);assert c.set_bone_track_keys(bone,[u.Vector(*v[:3]) for v in r],[u.Quat(*v[3:7]) for v in r],[u.Vector(*v[7:]) for v in r],False),bone
 c.close_bracket(False);assert E.save_loaded_asset(an,False)
for name in ['Score','Exchange','Pack','Panic','Watch','Fire','Command']:
 n='SW_Line_'+name;task=u.AssetImportTask();task.filename=str(D/(name+'.wav'));task.destination_path=out;task.destination_name=n;task.automated=task.replace_existing=task.save=True;T.import_asset_tasks([task]);a=u.load_asset(out+'/'+n);a.set_editor_property('loading_behavior',u.SoundWaveLoadingBehavior.FORCE_INLINE);a.set_sound_asset_compression_type(u.SoundAssetCompressionType.PCM);assert E.save_loaded_asset(a,False)
print('EX47 SUCCESS')

