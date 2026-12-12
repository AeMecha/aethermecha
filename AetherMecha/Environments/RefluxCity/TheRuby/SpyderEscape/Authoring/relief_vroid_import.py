"""Build native 24 fps animation takes on the five actual VRoid skeletons."""
import json,gzip,sys,os
from pathlib import Path
import unreal as u
A=Path(__file__).resolve().parent;sys.path.insert(0,str(A));from relief_vroid_cast import body,guard_mesh,evac_mesh,watch_take,RESIDENT,WATCH,D
src=A.parent/'Source/Relief';T=u.AssetToolsHelpers.get_asset_tools();E=u.EditorAssetLibrary
for role,cast in [('Resident',RESIDENT),('Watch',WATCH)]:
 for i,who in enumerate(cast):
  if os.getenv('SHUTTER_PICKUP') and (role!='Resident' or i!=9):continue
  if os.getenv('SWARM_PICKUPS') and (role!='Resident' or i not in (3,7,10,13,14,16)):continue
  if os.getenv('GRAY_PICKUP') and (role!='Watch' or i not in (0,1)):continue
  if os.getenv('RAIL_EYES') and ((role=='Resident' and i not in (8,9)) or (role=='Watch' and i not in (1,2,3))):continue
  if os.getenv('EXCHANGE_PASS') and role=='Watch' and i!=1:continue
  if os.getenv('SOLDIERS_ONLY') and role!='Watch':continue
  if os.getenv('BREACH_PICKUPS') and (role!='Watch' or i>1):continue
  if os.getenv('WATCH_PICKUP') and (role!='Watch' or i!=0):continue
  mesh=u.load_asset(evac_mesh(who) if role=='Resident' else guard_mesh(i));sk=mesh.skeleton;name=watch_take(i).split('/')[-1] if role=='Watch' else 'A_VR_'+role+str(i);fac=u.AnimSequenceFactory();fac.target_skeleton=sk
  an=u.load_asset(D+'/'+name) if E.does_asset_exist(D+'/'+name) else T.create_asset(name,D,u.AnimSequence,fac);assert an.get_skeleton()==sk;c=an.controller
  dat=json.load(gzip.open(src/('VR_'+role+str(i)+'.json.gz'),'rt'))
  c.open_bracket('VRoid performance',False);c.remove_all_bone_tracks(False);c.set_frame_rate(u.FrameRate(120,1),False);c.set_number_of_frames(u.FrameNumber(120),False);c.set_frame_rate(u.FrameRate(24,1),False);c.set_number_of_frames(u.FrameNumber(720),False)
  for bone,r in dat['tracks'].items():
   c.add_bone_curve(bone,False);assert c.set_bone_track_keys(bone,[u.Vector(*v[:3]) for v in r],[u.Quat(*v[3:7]) for v in r],[u.Vector(*v[7:]) for v in r],False),bone
  if role=='Watch':
   mnames=list(map(str,mesh.get_all_morph_target_names()));f=526 if i==0 else 571 if i==1 else 580+i*7
   for suffix,keys in {'ALL_Surprised':[(0,.02),(223,.06),(241,.24),(259,.43),(300,.15),(f-10,.13),(f+2,.66),(f+24,.34),(719,.23)],'BRW_Angry':[(0,.23),(232,.29),(250,.21),(262,.12),(302,.24),(f+12,.31),(719,.08)],'EYE_Surprised':[(0,.02),(235,.09),(248,.33),(260,.58),(281,.38),(310,.08),(f-3,.20),(f+2,.62),(f+28,.21),(719,.12)],'BRW_Sorrow':[(0,.03),(223,.04),(253,.18),(355,.13),(f-6,.08),(f+9,.40),(719,.26)],'MTH_A':[(0,.02),(233,.03),(252,.055),(285,.065),(f-4,.12),(f+4,.49),(f+29,.17),(719,.10)],'EYE_Close':[(0,0),(160+i*5,0),(162+i*5,.92),(165+i*5,0),(401+i*8,0),(403+i*8,.95),(407+i*8,0),(f+9,0),(f+11,.92),(f+15,.21)]}.items():
    if i==0 and suffix=='MTH_A':
     keys=sorted(dict(keys+[(272,.042),(276,.28),(280,.38),(286,.12),(294,.048)]).items())
    n=next((n for n in mnames if n.endswith(suffix)),None)
    if not n:continue
    sk.add_curve_meta_data(n);sk.set_curve_meta_data_morph_target(n,True);ident=u.AnimationCurveIdentifier();ident.set_curve_identifier(n,u.RawCurveTrackTypes.RCT_FLOAT)
    if not u.AnimationLibrary.does_curve_exist(an,n,u.RawCurveTrackTypes.RCT_FLOAT):c.add_curve(ident,4,False)
    assert c.set_curve_keys(ident,[u.RichCurveKey(time=f/24,value=v,interp_mode=u.RichCurveInterpMode.RCIM_LINEAR) for f,v in keys],False)
   E.save_loaded_asset(sk,False)
  if role=='Resident':
   from relief_cues import CIV
   st=int(CIV[i][3]*24);mnames=list(map(str,mesh.get_all_morph_target_names()));found=[]
   for suffix,peak in [('ALL_Surprised',.27),('EYE_Surprised',.56),('BRW_Sorrow',.34),('MTH_A',.23),('MTH_Down',.15)]:
    n=next((n for n in mnames if n.lower().endswith(suffix.lower())),None)
    if not n:continue
    found.append(n);sk.add_curve_meta_data(n);sk.set_curve_meta_data_morph_target(n,True);ident=u.AnimationCurveIdentifier();ident.set_curve_identifier(n,u.RawCurveTrackTypes.RCT_FLOAT)
    if not u.AnimationLibrary.does_curve_exist(an,n,u.RawCurveTrackTypes.RCT_FLOAT):c.add_curve(ident,4,False)
    keys={0:.012,max(1,st-18):.03,st-4:peak*.7,st+3:peak,st+21:peak*.55,st+41:peak*.87,st+60:peak*.49,635:peak*.56,665:peak*.27,692:peak*.22,704:peak*.94,719:peak*.86}
    assert c.set_curve_keys(ident,[u.RichCurveKey(time=f/24,value=v,interp_mode=u.RichCurveInterpMode.RCIM_LINEAR) for f,v in sorted(keys.items()) if 0<=f<=719],False)
   assert len(found)==5,(who,found);print('EVACUEE',i,who,len(found));E.save_loaded_asset(sk,False)
  c.close_bracket(False);assert E.save_loaded_asset(an,False)
print('EX47 SUCCESS')
