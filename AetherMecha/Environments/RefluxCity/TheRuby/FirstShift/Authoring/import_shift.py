from pathlib import Path
import json,gzip,struct
import unreal as u
s=Path(__file__).resolve().parents[1]/'Source'
E=u.EditorAssetLibrary;tools=u.AssetToolsHelpers.get_asset_tools()
base='/Game/AetherMecha/Cinematics/RefluxCity/FirstShift'
rig='/Game/AetherMecha/Characters/Jay/ReferenceEdition/SK_Jay_Reference'
mesh=u.load_asset(rig);skeleton=mesh.skeleton
for name in ('Berth','Stand','Speak','Repair'):
 path=base+'/Performance/A_FirstShift_'+name
 fac=u.AnimSequenceFactory();fac.target_skeleton=skeleton
 anim=E.load_asset(path) if E.does_asset_exist(path) else tools.create_asset(path.split('/')[-1],base+'/Performance',u.AnimSequence,fac)
 c=anim.controller;c.open_bracket('Jay at the berth and terminal',False)
 with gzip.open(s/(name+'.motion.gz'),'rb') as f:
  h=json.loads(f.read(struct.unpack('<I',f.read(4))[0]));samples=h['frames'];N=1+((samples-1+3)//4)*4
  c.remove_all_bone_tracks(False);c.set_frame_rate(u.FrameRate(120,1),False);c.set_number_of_frames(u.FrameNumber(120),False);c.set_frame_rate(u.FrameRate(24,1),False);c.set_number_of_frames(u.FrameNumber(N-1),False)
  for bone in h['bones']:
   rows=list(struct.iter_unpack('<7f',f.read(samples*28)));rows.extend([rows[-1]]*(N-samples))
   c.add_bone_curve(bone,False)
   assert c.set_bone_track_keys(bone,[u.Vector(*v[:3]) for v in rows],[u.Quat(*v[3:]) for v in rows],[u.Vector(1,1,1)]*N,False)
 for suffix,(ts,vs) in h['curves'].items():
  target=next(n for n in mesh.get_all_morph_target_names() if n.endswith(suffix))
  ident=u.AnimationCurveIdentifier();ident.set_curve_identifier(target,u.RawCurveTrackTypes.RCT_FLOAT)
  if not u.AnimationLibrary.does_curve_exist(anim,target,u.RawCurveTrackTypes.RCT_FLOAT):c.add_curve(ident,4,False)
  assert c.set_curve_keys(ident,[u.RichCurveKey(time=t,value=v,interp_mode=u.RichCurveInterpMode.RCIM_LINEAR) for t,v in zip(ts,vs)],False)
 c.close_bracket(False);assert E.save_loaded_asset(anim,False)
 # Compare the actual native contacts, including the hands at the tablet and the pillow.
 donor=json.load(gzip.open(s/(name+'.json.gz'),'rt'));errors=[]
 for f in [0,48,171,min(N-1,312)]:
  pose=u.AnimPoseExtensions.get_anim_pose_at_time(anim,f/24,u.AnimPoseEvaluationOptions())
  for bone in ('J_Bip_C_Head','J_Bip_L_Hand','J_Bip_R_Index3','J_Bip_R_Foot'):
   v=u.AnimPoseExtensions.get_bone_pose(pose,bone,u.AnimPoseSpaces.WORLD).translation
   original=u.Vector(*donor['samples'][f][donor['names'].index(bone)][:3]);errors.append((v-original).length())
 print('CONTACT ERROR IN CM',name,max(errors))
 assert max(errors)<1.2,(name,errors)
for n in ['SW_Wake_Recorded','SW_FirstShift_Mix']:
 task=u.AssetImportTask();task.filename=str(s/(n+'.wav'));task.destination_path=base+'/Audio';task.destination_name=n;task.replace_existing=True;task.automated=True;task.save=True
 tools.import_asset_tasks([task]);assert E.does_asset_exist(base+'/Audio/'+n)
print('FIRST_SHIFT_IMPORTED')
