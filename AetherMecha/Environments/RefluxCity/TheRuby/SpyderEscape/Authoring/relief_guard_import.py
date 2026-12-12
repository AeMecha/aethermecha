from pathlib import Path
import gzip,json,unreal as u
D=Path(__file__).resolve().parents[1]/'Source/Relief';out='/Game/AetherMecha/Cinematics/RefluxCity/SpyderEscape/Relief';E=u.EditorAssetLibrary;T=u.AssetToolsHelpers.get_asset_tools()
for who in ['Vale','Ivo','Harlan']:
 source='/Game/AetherMecha/Characters/TheRuby/AnimeCast/'+('Miners/SK_Ruby_Miner_' if who!='Vale' else 'SK_Ruby_')+who
 sk=u.load_asset(source)
 for mode in (['signal'] if who=='Harlan' else [])+['guard','withdraw']:
  n='A_Watch_'+who+'_'+mode;fac=u.AnimSequenceFactory();fac.target_skeleton=sk.skeleton;an=u.load_asset(out+'/'+n) if E.does_asset_exist(out+'/'+n) else T.create_asset(n,out,u.AnimSequence,fac);d=json.load(gzip.open(D/(who+'_'+mode+'.json.gz'),'rt'));c=an.controller
  c.open_bracket('Watch performance',False);c.remove_all_bone_tracks(False);c.set_frame_rate(u.FrameRate(120,1),False);c.set_number_of_frames(u.FrameNumber(120),False);c.set_frame_rate(u.FrameRate(24,1),False);c.set_number_of_frames(u.FrameNumber(d['total']-1),False)
  for n,r in d['tracks'].items():
   c.add_bone_curve(n,False);assert c.set_bone_track_keys(n,[u.Vector(*v[:3]) for v in r],[u.Quat(*v[3:7]) for v in r],[u.Vector(*v[7:]) for v in r],False)
  c.close_bracket(False);assert E.save_loaded_asset(an,False)
print('EX47 SUCCESS')

