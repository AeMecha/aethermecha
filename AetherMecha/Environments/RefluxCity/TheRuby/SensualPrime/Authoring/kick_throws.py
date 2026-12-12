"""Blend existing upper-body choreography onto the partnered groove. A two-beat window can be keyed to an individual kick."""
from pathlib import Path
import json,unreal as u,math
S=Path(__file__).resolve().parents[1]/'Source'
B='/Game/AetherMecha/Cinematics/RefluxCity/SensualPrime/Cast/'
root='/Game/AetherMecha/Characters/TheRuby/'
E=u.EditorAssetLibrary;T=u.AssetToolsHelpers.get_asset_tools();P=u.AnimPoseExtensions
rigs=json.loads((S/'partner_rigs.json').read_text());reach={}
choices=[
 ('House','Call','Rocketbox/Dances/A_m_dancing_cool','R',82),
 ('HairSample','Echo','AnimeCast/VRoid/HairSample/Dances/A_f_dancing_cool1','R',24),
 ('Sample4','Echo','AnimeCast/VRoid/HairSample/Dances/A_f_dancing_cool1','R',24)]
def slerp(qa,qb,t):
 a=qa.to_tuple();b=qb.to_tuple();dot=sum(x*y for x,y in zip(a,b))
 if dot<0:b=[-v for v in b];dot=-dot
 angle=math.acos(min(1.,dot))
 if angle<1.e-5:return qa
 d=math.sin(angle);l=math.sin(angle*(1-t))/d;r=math.sin(angle*t)/d
 return u.Quat(*(l*x+r*y for x,y in zip(a,b)))
for rig,role,path,side,peak_frame in choices:
 base=E.load_asset(B+'A_Partner_'+rig+'_'+role);take=E.load_asset(root+path);sk=base.get_editor_property('skeleton')
 retarget=sk!=take.get_editor_property('skeleton')
 name='A_KickThrow_'+rig+'_'+role;out=B+name
 if E.does_asset_exist(out):anim=E.load_asset(out)
 else:
  fac=u.AnimSequenceFactory();fac.target_skeleton=sk;anim=T.create_asset(name,B[:-1],u.AnimSequence,fac)
 c=anim.controller;c.open_bracket('Match arm arc to impact',False);c.remove_all_bone_tracks(False);c.set_frame_rate(u.FrameRate(120,1),False);c.set_number_of_frames(u.FrameNumber(120),False);c.set_frame_rate(u.FrameRate(24,1),False);c.set_number_of_frames(u.FrameNumber(208),False)
 bones=rigs[rig]['bones'];tracks={n:([],[],[]) for n in bones}
 prefix=('Bip01-'+side+'-') if rig=='House' else ('J_Bip_'+side+'_')
 arm={n for n in bones if n.startswith(prefix) and any(w in n for w in ('UpperArm','LowerArm','Forearm','Hand','Finger','Index','Little','Middle','Thumb','Ring'))}
 def at(a,f):return P.get_anim_pose_at_time(a,max(0.,min(f/24,a.get_play_length())),u.AnimPoseEvaluationOptions())
 for f in range(209):
  local=f%26;weight=math.sin(math.pi*local/26)**1.5
  p=at(base,f);q=at(take,peak_frame+local-13)
  for n,(pos,rot,scl) in tracks.items():
   t=P.get_bone_pose(p,n,u.AnimPoseSpaces.LOCAL)
   r=t.rotation
   if n in arm:
    captured=P.get_bone_pose(q,n,u.AnimPoseSpaces.LOCAL).rotation
    if retarget:
     src_ref=P.get_ref_bone_pose(q,n,u.AnimPoseSpaces.LOCAL).rotation
     dst_ref=P.get_ref_bone_pose(p,n,u.AnimPoseSpaces.LOCAL).rotation
     captured=captured*u.Quat(-src_ref.x,-src_ref.y,-src_ref.z,src_ref.w)*dst_ref
    if n==prefix+'UpperArm':
     parent=P.get_bone_pose(p,bones[n][0],u.AnimPoseSpaces.WORLD).rotation
     wr=P.get_bone_pose(q,n,u.AnimPoseSpaces.WORLD).rotation
     if retarget:
      sr=P.get_ref_bone_pose(q,n,u.AnimPoseSpaces.WORLD).rotation
      wr=wr*u.Quat(-sr.x,-sr.y,-sr.z,sr.w)*P.get_ref_bone_pose(p,n,u.AnimPoseSpaces.WORLD).rotation
     captured=u.Quat(-parent.x,-parent.y,-parent.z,parent.w)*wr
    r=slerp(r,captured,weight)
   pos.append(t.translation);rot.append(r);scl.append(t.scale3d)
 for n,(pos,rot,scl) in tracks.items():
  c.add_bone_curve(n,False);assert c.set_bone_track_keys(n,pos,rot,scl,False)
 c.close_bracket(False);assert E.save_loaded_asset(anim,False)
 points=[n for n in bones if any(s in n for s in ('Hand','Finger','Index','Middle','Little','Ring','Thumb','Forearm','LowerArm','Head','Toe','Foot'))]
 hand=prefix+'Hand';sign=1 if rig=='House' else -1;front=-1000.;rise=[]
 for f in range(209):
  p=at(anim,f)
  def xyz(n):return P.get_bone_pose(p,n,u.AnimPoseSpaces.WORLD).translation
  front=max(front,max(sign*xyz(n).y for n in points))
  if f in (0,13,26):rise.append(xyz(hand).z)
 assert rise[1]-min(rise[0],rise[2])>22 and rise[1]>max(rise[0],rise[2])+5,(rig,rise)
 reach[name]=round(front+.3,2);print('RECORDED_ARM_THROW',name,rise,reach[name])
(S/'kick_reach.json').write_text(json.dumps(reach,indent=2))
