"""Screen-only prop animation, performances and light cues for the line at Lock Nine."""
import math,random,unreal as u
from relief_cues import *
from relief_traffic import sweep
from relief_vroid_cast import guard_mesh,bone_name,watch_take
from relief_plasma_stage import build as stage_plasma
def stage_line(g):
 V=u.Vector
 seq,mesh,spawn,skel,sample,mainxf,anim,light,load,key,attach,intensity,B,D=[g[k] for k in ('seq','mesh','spawn','skel','sample','mainxf','anim','light','load','key','attach','intensity','B','D')]
 def glow(label,mat,shape='Sphere'):
  ob=mesh(label,'/Engine/BasicShapes/'+shape,material=D+'/M_Line_'+mat);ob.static_mesh_component.set_cast_shadow(False);return ob
 def impulse(t,fs):
  return sum(math.exp(-((t*24-f-1.0)/1.8)**2) for f in fs if abs(t*24-f)<7)
 def fxrow(a,b,r):
  a,b=V(*a),V(*b);d=b-a;mid=(a+b)*.5;q=u.MathLibrary.make_rot_from_z(d)
  return (*mid.to_tuple(),q.roll,q.pitch,q.yaw,r*.02,r*.02,max(.002,d.length()*.01))
 def makebeam(name,mat,fn,step=1):
  ob=glow(name,mat,'Cylinder');sample(ob,fn,step)
 def simplepose(a,n):
  p=u.AnimPoseExtensions.get_anim_pose_at_time(a,0.,u.AnimPoseEvaluationOptions());return u.AnimPoseExtensions.get_bone_pose(p,bone_name(n[6:]),u.AnimPoseSpaces.WORLD)
 def fit(label,kind,man,bone,loc,angle):
  ob=mesh(label,D+'/SM_Rail_'+kind);c=man.skeletal_mesh_component;r=u.AttachmentRule.KEEP_RELATIVE
  ob.attach_to_component(c,bone_name(bone[6:]),r,r,r,False);ref=simplepose(load(ads),bone);q=ref.rotation;rot=u.Quat(-q.x,-q.y,-q.z,q.w);tr=u.Transform()
  tr.scale3d=V(*(1/k for k in ref.scale3d.to_tuple()));tr.translation=rot.rotate_vector(V(*loc)-ref.translation)*tr.scale3d;tr.rotation=rot*angle;ob.set_actor_relative_transform(tr,False,False);return ob
 def flash_cards(label,events,source,size):
  for slot in range(2):
   ob=mesh(label+' | '+('discharge' if slot==0 else 'residual smoke'),'/Engine/BasicShapes/Plane',material=D+'/M_Rail_'+('Flash' if slot==0 else 'Gas'));ob.static_mesh_component.set_cast_shadow(False)
   def pulse(t,slot=slot):
    f=round(t*24);hit=max((n for n in events if n<=f),default=-100);age=f-hit
    start,direction=source(max(0,hit)/24);p=start+direction*(4+min(18,age)*1.3 if slot else 5.4)
    # Cross-barrel reflections in the service rail, smoke rises after the flash.
    if slot:
     age=min(16,age);p+=V(1.1*age,-.23*age,.82*age)
     amount=max(.00001,math.sin(math.pi*age/16)*(.14+.016*age))*size
    else:amount=(.29+(.07*(f%3))) * size if age==0 else .00001
    normal=V(.50,-.82,.21) if slot else direction
    rot=u.MathLibrary.make_rot_from_z(normal);return (*p.to_tuple(),rot.roll,rot.pitch,rot.yaw,max(.00001,amount),max(.00001,amount*(.91 if not slot else 1.17)),1)
   sample(ob,pulse,1)
 for i,(x,y,_) in enumerate(TROOPS):
  fs=rounds(i);ads=D+'/A_Rail_KeeperTerror' if i==1 else D+'/A_Watch_CoverAtGate' if i==5 else watch_take(i)
  man=skel('Lock keeper %02d | municipal rescue'%i,guard_mesh(i),(x,y,5))
  def position(t,i=i,fs=fs):
   x,y,z=soldier(i,t);y+=219*ramp(t,19.83,21.45) if i==2 else 0;return (x,y,z,0,0,180-6+i*2)
  b=sample(man,position,2);anim(b,man,[(0,N,ads)])
  if i>=1:
   track=b.find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack)[0];down=638+i*8
   track.get_sections()[0].set_range(0,down);settled=track.add_section();settled.set_range(down,TOTAL)
   pr=settled.params;pr.animation=load(D+'/A_Rail_Still'+str(i));settled.params=pr
  if i==0:
   # Slip the same performer's original fall to the overrun. The crowd closes over him.
   track=b.find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack)[0]
   section=track.get_sections()[0];section.set_range(0,274)
   fall=track.add_section();fall.set_range(274,303);params=fall.params;params.animation=load(ads)
   tick=seq.get_tick_resolution();params.start_frame_offset=u.FrameNumber(round(523*tick.numerator/(24*tick.denominator)));fall.params=params
   settled=track.add_section();settled.set_range(698,TOTAL);params=settled.params;params.animation=load(D+'/A_Rail_Still0');settled.params=params
   g['visible'](b,[(0,True),(298,False),(698,True),(fallen_contact(0),False)])
  gp=load(ads);h=simplepose(gp,'Bip01-Head').translation;hand=simplepose(gp,'Bip01-R-Hand').translation;other=simplepose(gp,'Bip01-L-Hand').translation;tor=simplepose(gp,'Bip01-Spine2').translation
  rp=simplepose(gp,'Bip01-R-Finger21').translation;lp=simplepose(gp,'Bip01-L-Finger21').translation
  axis=(lp-rp).get_safe_normal() if hasattr(lp-rp,'get_safe_normal') else (lp-rp)/(lp-rp).length()
  origin=rp-axis*1.4+V(0,0,6.1);wdir=u.MathLibrary.make_rot_from_yz(axis+V(0,0,-.18),V(0,0,1)).quaternion()
  carbine=fit('Lock keeper %02d | service carbine'%i,'Issued',man,'Bip01-R-Hand',origin.to_tuple(),wdir)
  if i==0:g['visible'](seq.add_possessable(carbine),[(0,True),(290,False)])
  if i>=2:
   down=638+i*8;g['visible'](seq.add_possessable(carbine),[(0,True),(down,False)])
   x,y,z=position(down/24)[:3];dropped=mesh('Drain | fallen equipment '+str(i),D+'/SM_Rail_Issued',(x-31+i*8,y+36,8));dropped.set_actor_rotation(u.Rotator(roll=88,pitch=2,yaw=-48+i*25),False)
   g['visible'](seq.add_possessable(dropped),[(0,False),(down,True),(SHELTER,False)])
  xf=carbine.root_component.get_relative_transform();localtip=xf.translation+xf.rotation.rotate_vector(V(0,74,0)*xf.scale3d);tips=[];directions=[]
  actor_rot=u.Rotator(yaw=180-6+i*2).quaternion()
  for f in range(N):
   pose=u.AnimPoseExtensions.get_anim_pose_at_time(gp,f/24,u.AnimPoseEvaluationOptions());wrist=u.AnimPoseExtensions.get_bone_pose(pose,bone_name('R-Hand'),u.AnimPoseSpaces.WORLD)
   directions.append((actor_rot*wrist.rotation*xf.rotation).rotate_vector(V(0,1,0)))
   tips.append((V(*position(f/24)[:3])+actor_rot.rotate_vector(wrist.translation+wrist.rotation.rotate_vector(localtip*wrist.scale3d))).to_tuple())
  if i in IMPACTS:
   letgo=IMPACTS[i]+5
   pose=u.AnimPoseExtensions.get_anim_pose_at_time(gp,letgo/24,u.AnimPoseEvaluationOptions())
   w=u.AnimPoseExtensions.get_bone_pose(pose,bone_name('R-Hand'),u.AnimPoseSpaces.WORLD)
   loc=V(*soldier(i,letgo/24))+actor_rot.rotate_vector(w.translation+w.rotation.rotate_vector(xf.translation*w.scale3d))
   angles=(actor_rot*w.rotation*xf.rotation).rotator();b,ch=mainxf(carbine)
   for channel,start in zip(ch[6:9],xf.scale3d.to_tuple()):
    key(channel,0,start);key(channel,letgo-1,start);key(channel,letgo,.00000001)
   loose=mesh('Rail %02d | carbine skids across the drain'%i,D+'/SM_Rail_Issued')
   def drop(t,i=i,release=letgo,pos=loc,rot=angles):
    f=t*24-release;v=max(0,min(1,f/14));stop=ramp(f,13,26);sg=-1 if i==0 else 1
    h=pos.z*(1-v*v)+8*v*v+5*math.sin(math.pi*stop);a=ramp(f,0,15)
    return (pos.x+sg*(26*v+14*stop),pos.y-19*v-12*stop,h,rot.roll+(83*sg-rot.roll)*a,rot.pitch*(1-a),rot.yaw+sg*(18*v+13*stop),*((1.,)*3 if f>=-.001 else (.00001,)*3))
   sample(loose,drop,1)
  def muzzle(t,i=i,tips=tips):return tips[min(N-1,round(t*24))]
  def soldierbeam(t,i=i,fs=fs):
   f=round(t*24);on=f in fs and fs.index(f)%3==1;point=V(*muzzle(t,i));direction=directions[f];d=140+(f*19)%195
   return fxrow((point+direction*d).to_tuple(),(point+direction*(d+63)).to_tuple(),.54 if on else .00001)
  makebeam('Lock keeper %02d | intermittent tracer'%i,'Flare',soldierbeam)
  def source(t,i=i):
   f=min(N-1,round(t*24));p=V(*muzzle(t,i));return p,directions[f]
  flash_cards('Lock keeper %02d'%i,fs,source,1.)
  if i in (1,5):
   events=NEAR_COVER if i==1 else LAST_COVER
   rim=mesh('Keeper %02d | flash facing the wet gate'%i,'/Engine/BasicShapes/Plane',material=D+'/M_Rail_Flash');rim.static_mesh_component.set_cast_shadow(False)
   def gateflash(t,events=events,src=source):
    f=round(t*24);prev=max((r for r in events if r<=f),default=events[0]);p,d=src(prev/24);p+=d*10.5
    rd=u.MathLibrary.make_rot_from_z(V(278,710,96)-p)
    size=((.47+.073*(prev%3)) if f==prev else .16 if f==prev+1 else .00001) if events[0]<=f<562 else .00001
    return (*p.to_tuple(),rd.roll,rd.pitch,rd.yaw,size,1.28*size,1)
   sample(rim,gateflash,1,515,563)
   lamp=light('Keeper %02d | contact flash on gloves and visor'%i,(x,y,150),(1,.43,.15),0,390)
   def lightpos(t,src=source):
    p,d=src(t);return (*p.to_tuple(),0,0,0)
   sample(lamp,lightpos,1,515,563);intensity(lamp,[(0,0),(516,0)]+[(f+k,v) for f in events for k,v in [(-1,0),(0,2340),(1,480),(2,0)]]+[(563,0)])
  ob=light('Lock keeper %02d | bounce off barricade'%i,(x,y-116,140),(1,.48,.15),0,295);intensity(ob,[(0,0)]+[(f+d,v) for f in fs for d,v in [(-1,0),(0,605),(1,95),(2,0)]])
 def las(t):return max([ramp(t,a,a+.08)*(1-ramp(t,b-.12,b)) for a,b in LASER])
 def mx(i,t):
  return MECH[i][0],MECH[i][1]
 for i,(x,y) in enumerate(MECH):
  mesh('EX-47E %d | planted work legs'%(i+1),D+'/SM_Line_EX47Legs',(x,y,4))
  hull=mesh('EX-47E %d | graphite field conversion'%(i+1),D+'/SM_Line_SealedHull')
  def torso(t,i=i,x=x,y=y):
   r=impulse(t,ROTARY) if i else las(t);s=shunt(t*24) if i else (.24*ramp(t*24,477,494)-.40*ramp(t*24,499,504)+.20*ramp(t*24,505,519))*(1-ramp(t*24,532,547))
   roll=.17*math.sin(.72*t+i)+2.4*s;pitch=.18*r+6.7*s;yaw=1.28*math.sin(.83*t+i)+10.7*s
   q=u.Rotator(roll=2.4*s,pitch=6.7*s,yaw=10.7*s).quaternion()
   hip=V(0,0,157);offset=hip-q.rotate_vector(hip)
   return (x+offset.x+4*s+.9*math.sin(.65*t+i),y+offset.y+1.8*r,4+offset.z-2.8*s*s+.72*math.sin(.85*t+i),roll,pitch,yaw)
  sample(hull,torso,1 if i else 2,0,TOTAL if i else N)
  support=mesh('EX-47E | outboard arm carriage '+str(i),D+'/SM_Line_ArmSupport');attach(support,hull)
  side=-1 if i else 1
  def pivot(t,side,body=torso):
   b=body(t);q=u.Rotator(roll=b[3],pitch=b[4],yaw=b[5]).quaternion()
   return V(*b[:3])+q.rotate_vector(V(side*152,-90,245))
  def aim(t,i=i,x=x,y=y,side=side,pivot=pivot):
   center=pivot(t,side)
   if not i:
    target=V(*sweep(t));f=t*24;shake=ramp(f,481,501)*(1-ramp(f,524,540));return (target+V(3.8*math.sin(f*1.65),0,4.3*math.sin(f*1.28))*shake).to_tuple()
   s=shunt(t*24-1.5);q=u.Rotator(roll=2.4*s,pitch=6.7*s,yaw=10.7*s).quaternion()
   return (center+q.rotate_vector(V(145*math.sin(t*1.19),-1400,-145+16*math.sin(t*.90)))).to_tuple()
  def mount(t,side=side,pivot=pivot,aim=aim):
   p=pivot(t,side);r=u.MathLibrary.make_rot_from_yz(V(*aim(t))-p,V(0,0,1));return (*p.to_tuple(),r.roll,r.pitch,r.yaw)
  weapon=mesh('EX-47E %d | integral '%(i+1)+('rotary forearm' if i else 'plasma forearm'),D+'/SM_Line_'+('RotaryForearm' if i else 'ArcForearm'));sample(weapon,mount,1,0,TOTAL if i else N)
  resting=mesh('EX-47E %d | lowered '%(i+1)+('plasma forearm' if i else 'rotary forearm'),D+'/SM_Line_'+('ArcForearm' if i else 'RotaryForearm'))
  def rest(t,side=-side,pivot=pivot,i=i):
   s=shunt(t*24-1) if i else 0;q=u.Rotator(roll=2.4*s,pitch=6.7*s,yaw=10.7*s).quaternion()
   p=pivot(t,side);r=u.MathLibrary.make_rot_from_yz(q.rotate_vector(V(side*.095,-.65,-.74)),q.rotate_vector(V(0,0,1)));return (*p.to_tuple(),r.roll,r.pitch,r.yaw)
  if i:
   comp=resting.static_mesh_component
   for slot in ('Charge','Lens','Iris'):
    ix=comp.get_material_index(slot)
    if ix>=0:comp.set_material(ix,load(D+('/M_Arc_Blank' if slot=='Iris' else '/M_Arc_Dormant')))
  sample(resting,rest,1 if i else 3,0,TOTAL if i else N)
  if not i:attach(mesh('EX47 | port rotary bearing',D+'/SM_Rail_Rotor'),resting)
  if i:
   drum=mesh('EX47 | revolving barrel cluster',D+'/SM_Rail_Rotor');attach(drum,weapon)
   def spin(t):
    # The bearing gets up to speed before the first visible discharge.
    age=t-ROTARY_IN/24
    lead=min(.29,max(0.,age+.29));drive=(CHARGE_FRAME-ROTARY_IN)/24
    coast=min(.30,max(0.,age-drive))
    angle=720*(lead*lead/.58+min(drive,max(0.,age))+coast-coast*coast/.60)
    return (0,0,0,0,angle,0)
   sample(drum,spin,1)
  def endpts(t,i=i,mount=mount,aim=aim):
   px,py,pz,roll,pitch,yaw=mount(t);vec=u.Rotator(roll=roll,pitch=pitch,yaw=yaw).quaternion().rotate_vector(V(0,1,0)).to_tuple();a=tuple(p+172*v for p,v in zip((px,py,pz),vec));ln=(math.dist(a,aim(t)) if not i else 510+88*math.sin(t*33))
   b=tuple(p+ln*v for p,v in zip(a,vec));return a,b
  def beam(t,i=i,ends=endpts):
   a,b=ends(t);r=1.57*las(t) if not i else (1.13 if round(t*24) in ROTARY else 0);return fxrow(a,b,max(r,.00001))
  if i:
   def rotarysource(t):
    a,b=endpts(t);d=V(*b)-V(*a);return V(*a),d/d.length()
   flash_cards('EX-47E | revolving cluster',ROTARY,rotarysource,2.4)
   from relief_afterheat import sustained_flash
   sustained_flash(g,rotarysource)
   def streak(t):
    a,d=rotarysource(t);f=round(t*24);on=f in ROTARY and f%4==0;start=135+(f*37)%220
    return fxrow((a+d*start).to_tuple(),(a+d*(start+127)).to_tuple(),1.02 if on else .00001)
   makebeam('Rotary | amber streaks','Flare',streak)
  else:plasma_camera=stage_plasma(g,mount,endpts)
  for j in range(2 if i else 4):
   ob=glow('Castoff | %d-%d'%(i,j),'Flare')
   def mot(t,i=i,j=j,ends=endpts):
    a,b=ends(t);v=las(t) if not i else (1 if round(t*24) in ROTARY else 0)
    p=a if i else b;q=(t*(3.55+j*.52)+j*.278)%1;size=(1-q)*v
    return (p[0]+q*(j-1)*27,p[1]+q*(j+1)*12,p[2]+q*(1-q)*78-q*q*25,0,0,t*142%360,max(.00001,.030*size),max(.00001,.057*size),max(.00001,.14*size))
   sample(ob,mot,1)
  if i:
   ob=light('EX-47E | rotary spill',(x+side*119,y-167,245),(1,.42,.11),0,750)
   intensity(ob,[(0,0),(ROTARY_IN-1,0)]+[(f,1950 if f in ROTARY else 490) for f in range(ROTARY_IN,CHARGE_FRAME)]+[(CHARGE_FRAME,90),(CHARGE_FRAME+2,0),(N-1,0)])
 # Physical contact with the rail: a danger lamp is knocked loose and swings on its remaining cable.
 ob=mesh('Exchange | hanging warning lamp','/Engine/BasicShapes/Sphere',material=D+'/M_Line_Warm')
 def swing(t):
  v=max(0,t-19.65);s=math.sin(v*4.45)*math.exp(-v*.39)*55;return (324+s,810,208+abs(s)*.17,0,0,0,.15,.15,.23)
 sample(ob,swing,2)
 lead=mesh('Exchange | torn drop cable','/Engine/BasicShapes/Cylinder',material=B+'/Set/M_Runner_Seal');sample(lead,lambda t:fxrow((324,810,616),swing(t)[:3],.63),2)
 return plasma_camera
