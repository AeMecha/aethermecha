"""Evaluate every frame of the new hand insert and the forest vision on the saved rigs."""
import json,unreal as u,math
from pathlib import Path
root=Path(__file__).resolve().parents[1]
folder='/Game/AetherMecha/Environments/RefluxCity/OpeningDream/Performance/'
out=Path('/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/BoardingBay')
def poses(name,n,start=0):
 clip=u.load_asset(folder+name);assert clip
 return [u.AnimPoseExtensions.get_anim_pose_at_time(clip,(i+start)/24.,u.AnimPoseEvaluationOptions()) for i in range(n)]
def joint(p,n,world=True):
 return u.AnimPoseExtensions.get_bone_pose(p,n,u.AnimPoseSpaces.WORLD if world else u.AnimPoseSpaces.LOCAL)
def position(p,n):return joint(p,n).translation.to_tuple()
def quat(p,n):return tuple(joint(p,n,False).rotation.to_tuple())
def degrees(a,b):return math.degrees(2*math.acos(min(1.,abs(sum(i*j for i,j in zip(a,b))))))
def checked(name,v):
 assert v,name
j=poses('A_Jay_Above_Reflux_FirstLight',153,168);report={}
for hand in ('J_Bip_L_Hand','J_Bip_R_Hand'):
 pts=[position(p,hand) for p in j];step=max(math.dist(a,b) for a,b in zip(pts,pts[1:]));checked(hand,step<.36);report['Jay '+hand]={'max_step_cm':step}
forest=poses('A_Lhaeira_SurfaceGlimpse',97,24);route=json.loads((root/'Source/Lhaeira_surface_route.json').read_text())[:97]
speeds=[]
for side in ['L','R']:
 def worldpoint(i):
  x,y,z,ang=route[i];cs=math.cos(math.radians(ang));sn=math.sin(math.radians(ang));a,b,c=position(forest[i],'J_Bip_'+side+'_Foot')
  return (x+a*cs-b*sn,y+a*sn+b*cs,z+c)
 pts=[worldpoint(i) for i in range(97)];speeds.append([math.dist(a,b) for a,b in zip(pts,pts[1:])])
for n in ['J_Bip_C_Head','J_Bip_C_Chest','J_Bip_L_UpperArm','J_Bip_R_Hand','J_Adj_L_FaceEye','LH_Lock_FrontR_3']:
 q=[quat(p,n) for p in forest];step=max(degrees(a,b) for a,b in zip(q,q[1:]));span=max(degrees(q[0],b) for b in q)
 checked(n,step<12 and span>.15);report[n]={'max_degrees_per_frame':round(step,3),'excursion_degrees':round(span,3)}
plant=sorted(min(a,b) for a,b in zip(*speeds));report['forest']={'travel_cm':round(math.dist(route[0][:2],route[-1][:2]),2),'median_stance_foot_step_cm':round(plant[len(plant)//2],4)}
checked('trajectory',30<report['forest']['travel_cm']<85)
checked('foot contact',report['forest']['median_stance_foot_step_cm']<1.)
(out/'Performance_Check.json').write_text(json.dumps(report,indent=2));print('DREAM_MOTION_CHECK',report)
