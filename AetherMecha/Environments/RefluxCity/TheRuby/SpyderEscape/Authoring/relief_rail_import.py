from pathlib import Path
import gzip,json,unreal as u
doc=json.load(gzip.open(Path(__file__).resolve().parents[1]/'Source/Relief/RailContactOverlay.json.gz','rt'));D='/Game/AetherMecha/Cinematics/RefluxCity/SpyderEscape/Relief'
E=u.EditorAssetLibrary;p=D+'/A_Watch_RailImpact'
an=E.load_asset(p) if E.does_asset_exist(p) else E.duplicate_asset(D+'/A_Watch_Breach1',p)
c=an.controller;c.open_bracket('The missed brace at the drain',False)
for n,rows in doc.items():
 assert c.set_bone_track_keys(n,[u.Vector(*v[:3]) for v in rows],[u.Quat(*v[3:7]) for v in rows],[u.Vector(*v[7:]) for v in rows],False),n
c.close_bracket(False);assert E.save_loaded_asset(an,False)
src=Path(__file__).resolve().parents[1]/'Source/Relief'
for j in range(6):
 pose=D+'/A_Rail_Still'+str(j);template=D+'/A_Watch_Breach'+str(j%2)
 rig=E.load_asset(template).get_skeleton()
 factory=u.AnimSequenceFactory();factory.target_skeleton=rig
 rest=E.load_asset(pose) if E.does_asset_exist(pose) else u.AssetToolsHelpers.get_asset_tools().create_asset(pose.split('/')[-1],D,u.AnimSequence,factory)
 ctl=rest.controller;ctl.open_bracket('Weight on the grating',False);ctl.remove_all_bone_tracks(False);ctl.set_frame_rate(u.FrameRate(120,1),False);ctl.set_number_of_frames(u.FrameNumber(120),False);ctl.set_frame_rate(u.FrameRate(24,1),False);ctl.set_number_of_frames(u.FrameNumber(24),False)
 original=json.load(gzip.open(src/('VR_Watch'+str(j%2)+'.json.gz'),'rt'))['tracks']
 for n,rows in original.items():
  v=rows[min(len(rows)-1,[680,684,655,702,673,649][j])];ctl.add_bone_curve(n,False);assert ctl.set_bone_track_keys(n,[u.Vector(*v[:3])]*25,[u.Quat(*v[3:7])]*25,[u.Vector(*v[7:])]*25,False)
 ctl.close_bracket(False);assert E.save_loaded_asset(rest,False)
print('EX47 SUCCESS')
