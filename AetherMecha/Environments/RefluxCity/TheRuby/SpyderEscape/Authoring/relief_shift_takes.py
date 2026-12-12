import gzip,json,sys
from pathlib import Path
a=Path(__file__).resolve().parent;sys.path.insert(0,str(a))
from relief_crowd_roles import roles,cast_mesh,cast_take
import unreal as u
E=u.EditorAssetLibrary;T=u.AssetToolsHelpers.get_asset_tools();src=a.parent/'Source/Relief'
for i in roles:
 path=cast_take(i);mesh=u.load_asset(cast_mesh(i));sk=mesh.skeleton;factory=u.AnimSequenceFactory();factory.target_skeleton=sk
 take=E.load_asset(path) if E.does_asset_exist(path) else T.create_asset(path.split('/')[-1],path.rsplit('/',1)[0],u.AnimSequence,factory)
 with gzip.open(src/('VR_Shift'+str(i)+'.json.gz'),'rt') as f:tracks=json.load(f)['tracks']
 ctl=take.controller;ctl.open_bracket('Shift-specific evacuation gait',False);ctl.remove_all_bone_tracks(False)
 ctl.set_frame_rate(u.FrameRate(120,1),False);ctl.set_number_of_frames(u.FrameNumber(120),False);ctl.set_frame_rate(u.FrameRate(24,1),False);ctl.set_number_of_frames(u.FrameNumber(720),False)
 for n,rows in tracks.items():
  ctl.add_bone_curve(n,False);assert ctl.set_bone_track_keys(n,[u.Vector(*v[:3]) for v in rows],[u.Quat(*v[3:7]) for v in rows],[u.Vector(*v[7:]) for v in rows],False),n
 ctl.close_bracket(False);assert E.save_loaded_asset(take,False);print('SHIFT TAKE',i,mesh.get_name(),take.get_number_of_sampled_keys() if hasattr(take,'get_number_of_sampled_keys') else 'saved')
print('EX47 SUCCESS')
