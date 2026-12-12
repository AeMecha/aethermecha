"""Import the forest performance on Lhaeira's own skeleton."""
from pathlib import Path
import gzip,json,unreal as u
s=Path(__file__).resolve().parents[1]/'Source'
folder='/Game/AetherMecha/Environments/RefluxCity/OpeningDream/Performance'
mesh=u.load_asset('/Game/AetherMecha/Characters/Lhaeira/SK_Lhaeira')
name='A_Lhaeira_SurfaceGlimpse';E=u.EditorAssetLibrary
fac=u.AnimSequenceFactory();fac.target_skeleton=mesh.skeleton
clip=E.load_asset(folder+'/'+name) if E.does_asset_exist(folder+'/'+name) else u.AssetToolsHelpers.get_asset_tools().create_asset(name,folder,u.AnimSequence,fac)
with gzip.open(s/'Lhaeira_surface_glimpse.json.gz','rt') as f:tracks=json.load(f)
c=clip.controller;c.open_bracket('Passing step, glance and breath',False);c.remove_all_bone_tracks(False)
c.set_frame_rate(u.FrameRate(6,1),False);c.set_frame_rate(u.FrameRate(24,1),False);c.set_number_of_frames(u.FrameNumber(24+len(next(iter(tracks.values())))-1),False)
for n,rows in tracks.items():
    rows=[rows[0]]*24+rows
    c.add_bone_curve(n,False)
    assert c.set_bone_track_keys(n,[u.Vector(*p[:3]) for p in rows],[u.Quat(*p[3:]) for p in rows],[u.Vector(1,1,1)]*len(rows),False),n
morph=next(str(n) for n in mesh.get_all_morph_target_names() if str(n).endswith('Fcl_EYE_Close'))
id=u.AnimationCurveIdentifier();id.set_curve_identifier(morph,u.RawCurveTrackTypes.RCT_FLOAT)
if not u.AnimationLibrary.does_curve_exist(clip,morph,u.RawCurveTrackTypes.RCT_FLOAT):c.add_curve(id,4,False)
assert c.set_curve_keys(id,[u.RichCurveKey(time=t+1.,value=v,interp_mode=u.RichCurveInterpMode.RCIM_LINEAR) for t,v in [(0,.018),(1.16,.018),(1.21,.34),(1.255,.96),(1.292,.96),(1.36,.40),(1.43,.07),(1.51,.018),(4.34,.022)]],False)
c.close_bracket(False);assert E.save_loaded_asset(clip,False)
# Follow her head with the perioral normal field used by the Nightwood skin.
ref=u.AnimPoseExtensions.get_reference_pose(mesh.skeleton)
bind=u.AnimPoseExtensions.get_ref_bone_pose(ref,'J_Bip_C_Head',u.AnimPoseSpaces.WORLD).rotation
inv=u.Quat(-bind.x,-bind.y,-bind.z,bind.w)
turn=[]
for i in range(24+len(next(iter(tracks.values())))):
    pose=u.AnimPoseExtensions.get_anim_pose_at_time(clip,i/24.,u.AnimPoseEvaluationOptions())
    q=u.AnimPoseExtensions.get_bone_pose(pose,'J_Bip_C_Head',u.AnimPoseSpaces.WORLD).rotation*inv
    turn.append([v*(1 if q.w>=0 else -1) for v in q.to_tuple()])
c.open_bracket('Face normals in head space',False)
for j,suffix in enumerate('XYZW'):
    n='MouthHead'+suffix;ident=u.AnimationCurveIdentifier();ident.set_curve_identifier(n,u.RawCurveTrackTypes.RCT_FLOAT)
    if not u.AnimationLibrary.does_curve_exist(clip,n,u.RawCurveTrackTypes.RCT_FLOAT):c.add_curve(ident,4,False)
    assert c.set_curve_keys(ident,[u.RichCurveKey(time=i/24.,value=row[j],interp_mode=u.RichCurveInterpMode.RCIM_LINEAR) for i,row in enumerate(turn)],False)
c.close_bracket(False);assert E.save_loaded_asset(clip,False)
print('GLIMPSE_ASSET_READY',len(tracks))
