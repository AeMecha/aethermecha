"""Bake additive film performances onto copies of the two current native keeper takes."""
from pathlib import Path
import sys,math,unreal as u
here=Path(__file__).resolve().parent;sys.path.insert(0,str(here))
from relief_cues import REVERSE_REPORTS,ramp
from relief_vroid_cast import D,guard_mesh
E=u.EditorAssetLibrary
for i,old,new in [(0,'A_Watch_Breach0','A_Rail_KeeperReport'),(1,'A_Watch_GuideAndFall','A_Rail_KeeperTerror')]:
 src=E.load_asset(D+'/'+old);dst=E.load_asset(D+'/'+new) if E.does_asset_exist(D+'/'+new) else E.duplicate_asset(D+'/'+old,D+'/'+new)
 c=dst.controller;c.open_bracket('Lock Nine performance and eyelines',False);m=E.load_asset(guard_mesh(i));sk=m.skeleton
 bones={'C_Chest':(1,.18,.16),'C_UpperChest':(.67,.25,0),'L_Shoulder':(-.57,0,.33),'R_Shoulder':(-.73,.2,-.33),'C_Neck':(-.46,0,.24),'C_Head':(-.55,0,.35),'L_UpperArm':(.35,.12,0),'R_UpperArm':(.43,.14,-.13)}
 bones={'J_Bip_'+k:v for k,v in bones.items()};bones.update({f'J_Adj_{s}_FaceEye':(1,0,1) for s in 'LR'})
 keys={b:[[],[],[]] for b in bones}
 for f in range(721):
  pose=u.AnimPoseExtensions.get_anim_pose_at_time(src,f/24,u.AnimPoseEvaluationOptions())
  hit=sum((1. if f>=n else 0)*math.exp(-max(0,f-n)/1.38)*a for n,a in zip(REVERSE_REPORTS,(4.4,3.7,5.2,4.8,4.3,3.7)))
  settle=sum(math.exp(-((f-n-2.5)/1.6)**2)*.76 for n in REVERSE_REPORTS);recoil=hit-settle
  fear=ramp(f,574,590)*(1-ramp(f,610,623));flinch=ramp(f,598,606)*(1-ramp(f,614,623))
  for b,(vx,vy,vz) in bones.items():
   tr=u.AnimPoseExtensions.get_bone_pose(pose,b,u.AnimPoseSpaces.LOCAL);world=u.AnimPoseExtensions.get_bone_pose(pose,b,u.AnimPoseSpaces.WORLD).rotation
   # Rotate in the capture's component axes before converting back to this joint's parent.
   if 'FaceEye' in b:pitch,yaw=(3*ramp(f,210,233)*(1-ramp(f,257,273)),5*ramp(f,217,235)*(1-ramp(f,255,270))) if i==0 else (9*fear-4*flinch,-9*fear+14*flinch)
   elif i==0:pitch,yaw=(vx*recoil,vz*recoil)
   else:pitch,yaw=(vx*(1.35*math.sin(f*.77)*fear+3.3*flinch),vz*(3*fear-10*flinch))
   dr=u.Rotator(roll=vy*(recoil if i==0 else 5.5*flinch),pitch=pitch,yaw=yaw).quaternion()
   q=tr.rotation*(u.Quat(-world.x,-world.y,-world.z,world.w)*dr*world);keys[b][0].append(tr.translation);keys[b][1].append(q);keys[b][2].append(tr.scale3d)
 if i==1:
  import gzip,json
  with gzip.open(here.parent/'Source/Relief/VisorHand.json.gz','rt') as f:arms=json.load(f)
  for b,rows in arms.items():
   keys[b]=([u.Vector(*r[:3]) for r in rows],[u.Quat(*r[3:7]) for r in rows],[u.Vector(*r[7:]) for r in rows])
 for b,(pos,rot,scale) in keys.items():
  if not c.set_bone_track_keys(b,pos,rot,scale,False):c.add_bone_curve(b,False);assert c.set_bone_track_keys(b,pos,rot,scale,False)
 names=list(map(str,m.get_all_morph_target_names()))
 curves=({'BRW_Angry':[(190,.16),(207,.51),(220,.45),(234,.24),(249,.17)],'EYE_Surprised':[(190,.04),(209,.13),(226,.34),(241,.50),(263,.52)],'MTH_A':[(196,.035),(214,.08),(228,.14),(246,.20)]} if i==0 else {'EYE_Surprised':[(558,.19),(572,.48),(587,.78),(601,.94),(610,.76),(617,.29)],'BRW_Sorrow':[(560,.07),(579,.36),(598,.68),(611,.41)],'MTH_A':[(565,.09),(577,.31),(583,.18),(592,.43),(597,.23),(607,.65),(617,.39)],'MTH_Down':[(562,.08),(581,.20),(605,.39),(618,.19)]})
 for suffix,ks in curves.items():
  n=next((n for n in names if n.endswith(suffix)),None)
  if not n:continue
  sk.add_curve_meta_data(n);sk.set_curve_meta_data_morph_target(n,True);ident=u.AnimationCurveIdentifier();ident.set_curve_identifier(n,u.RawCurveTrackTypes.RCT_FLOAT)
  if not u.AnimationLibrary.does_curve_exist(dst,n,u.RawCurveTrackTypes.RCT_FLOAT):c.add_curve(ident,4,False)
  for f,v in ks:assert c.set_curve_key(ident,u.RichCurveKey(time=f/24,value=v,interp_mode=u.RichCurveInterpMode.RCIM_LINEAR),False)
 c.close_bracket(False)
 if i==1:
  # The original passing blink and squint run through this insert. Sample both
  # borders before replacing the interior so the adjoining fall plays as authored.
  options=u.AnimPoseEvaluationOptions();poses=[u.AnimPoseExtensions.get_anim_pose_at_time(dst,f/24,options) for f in range(586,606)]
  c.open_bracket('Act the shadow crossing the face',False)
  for suffix,peak in [('EYE_Close',0.),('EYE_Surprised',.94),('BRW_Angry',.035),('BRW_Sorrow',.39),('ALL_Surprised',.70),('MTH_A',.46)]:
   n=next(n for n in names if n.endswith(suffix));ident=u.AnimationCurveIdentifier();ident.set_curve_identifier(n,u.RawCurveTrackTypes.RCT_FLOAT)
   for k,pose in enumerate(poses):
    f=k+586;w=ramp(f,586,591)*(1.-ramp(f,600,605))
    old=u.AnimPoseExtensions.get_curve_weight(pose,n);v=old*(1.-w)+peak*w
    assert c.set_curve_key(ident,u.RichCurveKey(time=f/24,value=v,interp_mode=u.RichCurveInterpMode.RCIM_LINEAR),False)
  c.close_bracket(False)
 assert E.save_loaded_asset(dst,False)
print('EX47 SUCCESS')

