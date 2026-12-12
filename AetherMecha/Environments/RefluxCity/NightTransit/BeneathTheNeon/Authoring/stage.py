"""Build the alternate episode ending from the original transit layout and new native shots."""
import os,sys,json,math
from pathlib import Path
import unreal as u
own=Path(__file__).resolve().parent;D=own.parent/'Source';old=own.parents[1]/'Authoring'
sys.path.insert(0,str(old));os.environ['TRANSIT_LAYOUT_ONLY']='1'
from assets import B,load,E,tools
P=B+'/BeneathTheNeon';E.make_directory(P)
def authored(name,cls,factory):return load(P+'/'+name) if E.does_asset_exist(P+'/'+name) else tools.create_asset(name,P,cls,factory)
def distance(t):
 # Two minutes of steady transit, followed by a 17-second braking roll into Cinder Row.
 return 128*min(t,125)+128*(lambda x:x-x*x/34)(min(17,max(0,t-125)))
template=(old/'stage.py').read_text().split('# Wide exterior, front three-quarter')[0]
for a,b in [('N=720;','N=5520;'),("mapname=B+'/L_NightTransit'","mapname=P+'/L_BeneathTheNeon'"),("seq=new('LS_Jay_NightTransit'","seq=authored('LS_BeneathTheNeon'"),('return 340*t+37*math.sin(.13*t)','return distance(t)'),("B+'/A_Jay_TrainExchange'","P+'/A_JayConversation'"),("B+'/A_Ryder_TrainExchange'","P+'/A_RyderConversation'"),("B+'/MI_Ryder_BulletinGlass'","P+'/MI_Ryder_BulletinGlass'"),('for f in range(0,N+1,4):\n        t=f/24;key','for f in list(range(0,3433,4))+[N]:\n        t=f/24;key')]:
 assert a in template,a
 template=template.replace(a,b)
__file__=str(old/'stage.py');exec(compile(template,__file__,'exec'),globals())
# This tenement otherwise cuts through the workshop soundstage.
for neighbor in A.get_all_level_actors():
 if neighbor.get_actor_label()=='Lower ward / (4, 7)':
  p=neighbor.get_actor_location();neighbor.set_actor_location(V(p.x,p.y-2580,p.z),False,False)
assets=json.loads((D/'assets.json').read_text())
def which(n):return n if n.startswith('/') else assets[n]
def art(n,model,p,scale=1,yaw=0,folder='Basin'):
 return mesh(n,which(model),p,(scale,)*3 if isinstance(scale,(int,float)) else scale,yaw,folder=folder)
def box(n,p,d,mat='Iron'):return mesh(n,cube,p,tuple(v/100 for v in d),mat=mat,folder='Basin / structure')
def sign(n,design,p,w,h,yaw=0,aboard=False):
 a=mesh(n,'Neon_DisplayCase',p,(w/1196,.12,h/598),yaw,folder='Signs')
 c=a.static_mesh_component;c.set_material(c.get_material_index('LineDisplay'),load((B+'/M_RCN_Phosphor') if design=='News' else P+'/M_'+design))
 if aboard:ride(a)
 return a
def pathkeys(a,points):
 b,ch=transform(a)
 for sec,x,y,z in points:
  for c,val in zip(ch,(x,y,z)):key(c,round(sec*24),val)
 return b
def ske(n,model,take,p,yaw,scale=1,start=0,end=230,trail=None,offset=0,rate=1):
 a=spawn(u.SkeletalMeshActor,n,p,R(yaw=yaw),'People');a.set_actor_scale3d(V(scale,scale,scale));a.set_actor_enable_collision(False)
 c=a.skeletal_mesh_component;m=load(which(model));clip=load(which(take));assert m.skeleton==clip.get_editor_property('skeleton'),(n,model,take)
 c.set_skeletal_mesh_asset(m);c.set_animation_mode(u.AnimationMode.ANIMATION_SINGLE_NODE);c.set_animation(clip);c.set_forced_lod(1)
 b=pathkeys(a,trail) if trail else seq.add_possessable(a)
 s=b.add_track(u.MovieSceneSkeletalAnimationTrack).add_section();s.set_range(round(start*24),round(end*24))
 q=s.params;q.animation=clip;q.play_rate=u.MovieSceneTimeWarpExtensions.make_time_warp(rate);q.first_loop_start_frame_offset=u.FrameNumber(round(offset*24000));s.params=q
 if model.endswith('FlightBomber'):
  fit=u.Transform();fit.scale3d=V(.89,.885,.935);fit.translation=V(0,.1,9.88)
  groom(a,seq,n+' / fibers',cast+'/GR_Jay_CapTuck',load(cast+'/M_Jay_IndoorFibers'),load(cast+'/Jay_CapTuckMotion_strands_cache'),fit,[(round(start*24),round(end*24),.78,0)]).get_owner().tags=['NightTransit']
  for slot in ('JayRef_Hair','JayRef_Lock'):
   k=c.get_material_index(slot)
   if k>=0:c.set_material(k,load(dream+'/Grooms/CloudWind/M_CloudCardMask'))
 return a
def mover(n,who,p,sec,duration,yaw,rate=1):
 d=math.radians(yaw+90);end=(p[0]+96*duration*math.cos(d)*rate,p[1]+96*duration*math.sin(d)*rate,p[2])
 return ske(n,'SK_Jay_FlightBomber' if who=='Jay' else 'SK_Ryder',P+'/A_'+who+'Homeward',p,yaw,1,sec,sec+duration,[(sec,*p),(sec+duration,*end)],rate=rate)
def glow(n,p,aim,col,power,r=850,w=78,h=42):
 return rect(n,p,aim,col,power,w,h,r)
def intensity(a,vals):
 c=prop(seq.add_possessable(a),a.light_component,'Intensity','Intensity')
 for t,k in vals:key(c,round(t*24),k)
def rot(a,index,points):
 b,ch=transform(a)
 for sec,v in points:key(ch[index],round(sec*24),v)
def piece(n,p,model,scale=1,yaw=0):return art(n,P+'/SM_'+model,p,scale,yaw)
warm=(1,.55,.245);blue=(.13,.43,.92);mint=(.15,.77,.56);pink=(.90,.13,.44)
# End-of-car bulletin on the vestibule wall faces toward the seats.
sign('Transit authority / vestibule CRT','News',(433,-13,262),113,57,-90,True)
red=rect('Crimson advertisement through glass',(-18,118,233),(-49,56,208),(.99,.035,.075),8,65,40,200)
green=rect('Return from the municipal bulletin',(44,-2,240),(-49,19,220),(.22,.85,.37),2.5,64,30,210)
for a,base in [(red,9.0),(green,3.6)]:
 c=prop(ride(a),a.light_component,'Intensity','Intensity')
 for f in range(0,1441,6):
  t=f/24
  val=base*(.06+max(0,math.sin(.61*t-.8))**4) if a==red else base*(.09+math.exp(-((t-50.25)/2.15)**2))
  key(c,f,val)
# Tiered inhabited basin beneath the upper concourse.
for i in range(10):
 x=2000*i-4200
 if i in (2,8):mesh('Overhead basalt | '+str(i),'HangingCathedrals',(x,12000,8800),(1.3,.93,.63))
 if i%2==0:
  a=spawn(u.SpotLight,'Cavern inspection beam '+str(i),(x,2600,1000),R(pitch=44,yaw=68))
  c=a.light_component;c.set_mobility(u.ComponentMobility.MOVABLE);c.set_intensity(700000);c.set_attenuation_radius(10500);c.set_inner_cone_angle(8);c.set_outer_cone_angle(19);c.set_light_color(u.LinearColor(.25,.49,.82,1));c.set_volumetric_scattering_intensity(.70)
  rot(a,5,[(0,62),(67,75),(142,62),(230,71)])
for z,y,spd in [(-1240,3310,-180),(1840,9400,214)]:
 for i in range(-4,15):mesh('Upper crossing / elevated guideway','ElevatedWay',(i*2000,y,z),(.999,.86,1))
 a=mesh('Intersecting freight '+str(z),'Fleet_Express',(9000-spd*65,y,z+24),yaw=180 if spd<0 else 0)
 pathkeys(a,[(0,9000-spd*65,y,z+24),(230,9000+spd*165,y,z+24)])
for name in ['wards.py','workshop.py','edit.py']:
 exec(compile((own/name).read_text(),str(own/name),'exec'),globals())
