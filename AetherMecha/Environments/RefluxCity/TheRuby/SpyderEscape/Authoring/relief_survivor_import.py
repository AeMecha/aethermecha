"""Apply the three performance pickups on their original skeletons."""
from pathlib import Path
import gzip,json,sys,os,unreal as u
here=Path(__file__).resolve().parent;sys.path.insert(0,str(here))
from relief_crowd_roles import cast_mesh
from relief_cues import TOTAL,REFUGE_EXIT
from relief_vroid_cast import D
src=here.parent/'Source/Relief';E=u.EditorAssetLibrary
jobs=[('KeeperStruggle','A_Watch_GuideAndFall',None),('RefugeSleeve','A_Refuge_Aftershock',None)]
jobs += [('RefugeShift'+str(i),'A_RefugeShift'+str(i),cast_mesh(i)) for i in (1,6,8,11,15,17,20)]
jobs += [('Threshold'+str(i),'A_Threshold'+str(i),cast_mesh(i)) for i in (8,9)]
for name,take,mesh in jobs:
 if os.getenv('REFUGE_TAKE') and name not in os.environ['REFUGE_TAKE'].split(','):continue
 path=D+'/'+take
 if E.does_asset_exist(path):an=E.load_asset(path)
 else:
  fac=u.AnimSequenceFactory();fac.target_skeleton=E.load_asset(mesh).skeleton;an=u.AssetToolsHelpers.get_asset_tools().create_asset(take,D,u.AnimSequence,fac)
 c=an.controller;c.open_bracket('Lock Nine performance pickup',False)
 if mesh:
  c.remove_all_bone_tracks(False);c.set_frame_rate(u.FrameRate(120,1),False);c.set_number_of_frames(u.FrameNumber(120),False);c.set_frame_rate(u.FrameRate(24,1),False);c.set_number_of_frames(u.FrameNumber((TOTAL-REFUGE_EXIT+12) if name.startswith('Threshold') else 360 if name=='RefugeShift8' else 492),False)
 with gzip.open(src/(name+'.json.gz'),'rt') as file:tracks=json.load(file)
 for b,rows in tracks.items():
  if name.startswith('Threshold') and len(rows)>1:rows=[rows[0]]*12+rows
  args=(b,[u.Vector(*r[:3]) for r in rows],[u.Quat(*r[3:7]) for r in rows],[u.Vector(*r[7:]) for r in rows],False)
  if mesh:c.add_bone_curve(b,False)
  try:ok=c.set_bone_track_keys(*args)
  except RuntimeError:ok=False
  if not ok:c.add_bone_curve(b,False);assert c.set_bone_track_keys(*args),b
 if name.startswith('Threshold'):
  head=E.load_asset(mesh);sk=head.skeleton;available=list(map(str,head.get_all_morph_target_names()))
  runner=name=='Threshold8'
  curves={'EYE_Surprised':[(0,.10),(27,.19),(43,.49),(66,.60),(103,.43),(136,.20),(169,.12),(288,.16)],
          'BRW_Sorrow':[(0,.22),(37,.40),(59,.61),(127,.46),(161,.29),(288,.26)],
          'MTH_A':[(0,.08),(29,.11),(48,.27),(82,.18),(109,.11),(121,.035),(153,.07),(288,.12)],
          'EYE_Close':[(0,0),(24,0),(26,.92),(30,0),(116,0),(119,.95),(123,0),(194,0),(197,.89),(201,0),(288,0)]}
  if not runner:curves={'BRW_Sorrow':[(0,.34),(54,.45),(96,.54),(141,.37),(288,.22)],'MTH_A':[(0,.12),(65,.18),(99,.08),(158,.045),(288,.095)],'EYE_Close':[(0,0),(43,0),(46,.97),(50,0),(151,0),(154,.95),(159,0),(288,0)]}
  for suffix,extra in {'BRW_Sorrow':[(210,.19),(285,.12),(340,.25),(376,.51 if runner else .36),(408,.39)],'EYE_Close':[(279,0),(282,.90),(285,0),(350,0),(353,.90),(357,0),(408,0)],'MTH_A':[(235,.04),(292,.045),(346,.07),(365,.13 if runner else .025),(408,.06)]}.items():curves[suffix]=sorted(dict(curves.get(suffix,[])+extra).items())
  found=[]
  for suffix,keys in curves.items():
   n=next((v for v in available if v.endswith(suffix)),None)
   if not n:continue
   found.append(n);sk.add_curve_meta_data(n);sk.set_curve_meta_data_morph_target(n,True)
   ident=u.AnimationCurveIdentifier();ident.set_curve_identifier(n,u.RawCurveTrackTypes.RCT_FLOAT)
   if not u.AnimationLibrary.does_curve_exist(an,n,u.RawCurveTrackTypes.RCT_FLOAT):c.add_curve(ident,4,False)
   assert c.set_curve_keys(ident,[u.RichCurveKey(time=(12+f)/24,value=v,interp_mode=u.RichCurveInterpMode.RCIM_LINEAR) for f,v in keys],False)
  assert len(found)>=2,(name,available);E.save_loaded_asset(sk,False)
 c.close_bracket(False);assert E.save_loaded_asset(an,False)
print('EX47 SUCCESS')
