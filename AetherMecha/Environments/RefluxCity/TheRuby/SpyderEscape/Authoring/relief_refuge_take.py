"""A reaction on the original civilian rig, starting on her last sheltered pose."""
import json,gzip,math,sys
from pathlib import Path
import unreal as u
a=Path(__file__).resolve().parent;sys.path.insert(0,str(a))
from relief_cues import N,TOTAL,SHELTER,ramp
from relief_vroid_cast import D,evac_mesh
src=a.parent/'Source/Relief'
data=json.load(gzip.open(src/'VR_Resident9.json.gz','rt'))['tracks']
for name,values in json.load(gzip.open(src/'VR_ShelterFingers.json.gz','rt')).items():data[name]=values
ref=json.loads((src/'VR_Sample3.json').read_text())
bone={n:(data[n][-1] if n in data else row[1]) for n,row in ref.items()}
plant=json.loads((src/'RefugePlantedBoot.json').read_text())
world={};identity=u.Quat(0,0,0,1)
for n,(parent,*_) in ref.items():world[n]=world.get(parent,identity)*u.Quat(*bone[n][3:7])
def inv(q):return u.Quat(-q.x,-q.y,-q.z,q.w)
def blend_rotation(a,b,t):
 aa=(a.x,a.y,a.z,a.w);sign=1 if sum(x*y for x,y in zip(aa,b))>=0 else -1
 v=[x*(1-t)+sign*y*t for x,y in zip(aa,b)];norm=math.sqrt(sum(x*x for x in v));return u.Quat(*(x/norm for x in v))
rig=u.load_asset(evac_mesh('Sample3'));e=u.EditorAssetLibrary
path=D+'/A_Refuge_Aftershock'
if e.does_asset_exist(path):an=u.load_asset(path)
else:
 fac=u.AnimSequenceFactory();fac.target_skeleton=rig.skeleton;an=u.AssetToolsHelpers.get_asset_tools().create_asset(path.split('/')[-1],D,u.AnimSequence,fac)
count=1080-N;c=an.controller;c.open_bracket('Brace against the door',False);c.remove_all_bone_tracks(False)
c.set_frame_rate(u.FrameRate(120,1),False);c.set_number_of_frames(u.FrameNumber(120),False);c.set_frame_rate(u.FrameRate(24,1),False);c.set_number_of_frames(u.FrameNumber(count),False)
# World-space rotation axes expressed in the native, unturned performer's space.
motion={'J_Bip_C_Spine':(7,0,2),'J_Bip_C_Chest':(10,0,-3),'J_Bip_C_Neck':(11,0,7),'J_Bip_C_Head':(6,0,6),'J_Bip_L_Shoulder':(-4,4,1),'J_Bip_R_Shoulder':(-5,-5,0),'J_Bip_L_UpperArm':(-17,-9,0),'J_Bip_R_UpperArm':(-22,7,0),'J_Bip_L_LowerArm':(-21,4,3),'J_Bip_R_LowerArm':(-26,-3,-5)}
base_tracks={}
for n in sorted(set(data)|set(motion)):
 value=bone[n];base=u.Quat(*value[3:7]);parent=world.get(ref[n][0],identity);rots=[];positions=[];scales=[]
 for j in range(count+1):
  f=j+N;flinch=ramp(f,SHELTER-1,SHELTER+8)*(1-.74*ramp(f,SHELTER+16,SHELTER+79)-.14*ramp(f,SHELTER+84,1080))
  k=flinch;ax,ay,az=motion.get(n,(0,0,0))
  breath=.95*math.sin(j/19)*ramp(j,0,25) if n=='J_Bip_C_Chest' else 0
  gaze=-11*ramp(f,SHELTER+47,SHELTER+100) if n in ('J_Bip_C_Neck','J_Bip_C_Head') else 0
  q=u.Rotator(roll=ax*k+breath,pitch=ay*k,yaw=az*k+gaze).quaternion()
  settled=blend_rotation(base,plant[n],ramp(f,731,777)) if n in plant else base
  rots.append(inv(parent)*q*parent*settled);positions.append(u.Vector(value[0],value[1]+(.022*flinch if n=='J_Bip_C_Hips' else 0),value[2]));scales.append(u.Vector(*value[7:]))
 base_tracks[n]=[[*v.to_tuple(),*q.to_tuple(),*s.to_tuple()] for v,q,s in zip(positions,rots,scales)]
 c.add_bone_curve(n,False);assert c.set_bone_track_keys(n,positions,rots,scales,False)
for suffix,keys in {'EYE_Close':[(0,0),(181,0),(184,.95),(190,.84),(197,.04),(261,0),(264,.78),(267,0)],'BRW_Sorrow':[(0,.21),(181,.19),(190,.64),(268,.39),(360,.35)],'MTH_A':[(0,.03),(180,.02),(190,.29),(208,.13),(252,.03)],'EYE_Surprised':[(0,.15),(188,.41),(210,.68),(272,.46)]}.items():
 n=next((str(n) for n in rig.get_all_morph_target_names() if str(n).endswith(suffix)),None)
 if not n:continue
 ident=u.AnimationCurveIdentifier();ident.set_curve_identifier(n,u.RawCurveTrackTypes.RCT_FLOAT)
 if not u.AnimationLibrary.does_curve_exist(an,n,u.RawCurveTrackTypes.RCT_FLOAT):c.add_curve(ident,4,False)
 assert c.set_curve_keys(ident,[u.RichCurveKey(time=f/24,value=v,interp_mode=u.RichCurveInterpMode.RCIM_LINEAR) for f,v in keys],False)
with gzip.open(src/'RefugeBase.json.gz','wt',compresslevel=2) as out:json.dump(base_tracks,out,separators=(',',':'))
c.close_bracket(False);assert e.save_loaded_asset(an,False)
print('EX47 SUCCESS')


