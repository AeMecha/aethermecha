"""Keeper overrun, return to his mark, the loss of Unit Two and the shelter-side reaction."""
import math,random
import unreal as u
from relief_cues import N,TOTAL,WARNING,BLAST,SHELTER,MECH,ramp,soldier,fallen_contact
def stage(g):
 spawn,mesh,attach,sample,light,intensity,visible,seq,load,B,D,A=[g[k] for k in ('spawn','mesh','attach','sample','light','intensity','visible','seq','load','B','D','A')]
 vec=u.Vector
 def orient(forward,normal):
  r=u.MathLibrary.make_rot_from_yz(vec(*forward),vec(*normal))
  return r.roll,r.pitch,r.yaw
 def hunter(label,pos,lo,hi,curve,phase,scale,rate=.86,feeding=False):
  root=spawn(u.TargetPoint,label,pos)
  def move(t):
   p,forward,normal=curve(t*24);return (*p,*orient(forward,normal),scale,scale,scale)
  sample(root,move,1,lo,hi)
  for layer in ('Hide','Marrow','Alloy','Eyes','Feelers'):
   ob=spawn(u.GeometryCacheActor,label+' | '+layer);attach(ob,root)
   co=ob.get_geometry_cache_component();gc=load(D+'/GC_Breach_'+layer if feeding else B+'/Set/GC_Pack_'+layer);co.set_geometry_cache(gc);co.set_cast_shadow(False)
   b=seq.add_possessable(ob);visible(b,[(0,False),(lo,True),(hi,False)])
   s=b.add_track(u.MovieSceneGeometryCacheTrack).add_section();s.set_range(lo,hi)
   p=s.params;p.geometry_cache_asset=gc;p.play_rate=rate
   fps=seq.get_tick_resolution();p.first_loop_start_frame_offset=u.FrameNumber(round(((80+phase) if feeding else phase)*fps.numerator/(24*fps.denominator)));s.params=p
  return root
 kx,ky,_=soldier(0,274/24)
 for j,(ox,oy,dx,dy,phase,size) in enumerate([(-148,-114,139,140,3,.92),(177,-79,-168,122,10,1.02),(11,-175,25,168,6,.99),(-124,142,172,-89,1,.93)]):
  def cross(f,ox=ox,oy=oy,dx=dx,dy=dy,j=j):
   v=ramp(f,266+2*j,300+j);return ((kx+ox+dx*v,ky+oy+dy*v,4+j*.77),(dx,dy,-.09),(0,0,1))
  hunter('Keeper overrun | crossing '+str(j),(kx,ky,0),271,302,cross,phase,size,1.03)
 bounce=light('Keeper overrun | reflection in the shoulder', (kx-89,ky+71,168),(.46,.58,.64),0,328)
 intensity(bounce,[(0,0),(273,0),(274,195),(284,155),(297,65),(299,0)])
 # The silhouette, shoulder specular, claws, eyes, and jaw belong to a single moving animal.
 def cross_gap(f):
  u0=(f-517)/45;d=math.sin(u0*3.4)
  return ((kx-124+230*u0,ky+29-88*u0+7*d,5.0),(230,-88+24*math.cos(u0*3.4),0),(0,0,1))
 hunter('The gap | crossing stalker',(kx,ky,0),517,562,cross_gap,4,.96,.72)
 grazing=light('The gap | wet shoulder in cross light',(kx-39,ky+95,185),(.44,.64,.76),0,385,(kx,ky-10,66));grazing.light_component.set_lighting_channels(True,True,False)
 intensity(grazing,[(0,0),(516,0),(518,430),(544,520),(561,390),(562,0)])
 mx,my=MECH[1];hull=next(ob for ob in A.get_all_level_actors() if ob.get_actor_label()=='EX-47E 2 | graphite field conversion' and 'PumpExchangeLine' in map(str,ob.tags))
 stripe=mesh('Unit Two | chipped double shift stripe',D+'/SM_UnitTwo_ShiftStripe');attach(stripe,hull);visible(seq.add_possessable(stripe),[(0,True),(SHELTER,False)])
 for j,f in enumerate([783,784,787,801]):
  ob=mesh('Unit Two | laminate fracture '+str(j),D+'/SM_UnitTwo_Fracture'+str(j));attach(ob,hull);ob.static_mesh_component.set_cast_shadow(False);visible(seq.add_possessable(ob),([(0,False),(f,True),(801,False)] if j<3 else [(0,False)]))
 for side in ('Canopy','Port hinge'):
  for layer in ('Hide','Marrow','Alloy','Eyes','Feelers'):
   ob=spawn(u.GeometryCacheActor,side+' | pry '+layer);attach(ob,hull)
   # A smaller attacker holds the far jamb. Its opposite hand stays out of the central strike.
   if side=='Port hinge':
    ob.set_actor_relative_rotation(u.Rotator(yaw=-69),False,False);ob.set_actor_relative_scale3d(vec(.76,.76,.76));ob.set_actor_relative_location(vec(36,-2,21),False,False)
   cp=ob.get_geometry_cache_component();gc=load(D+'/GC_UnitTwo_Rake'+layer);cp.set_geometry_cache(gc);cp.set_cast_shadow(False)
   b=seq.add_possessable(ob);visible(b,[(0,False),(698,True),(BLAST+2,False)]);sec=b.add_track(u.MovieSceneGeometryCacheTrack).add_section();sec.set_range(698,BLAST+2)
   p=sec.params;p.geometry_cache_asset=gc;p.play_rate=1 if side=='Canopy' else .81;sec.params=p
 # The first unit takes weight at its windshield hinge while the plasma arm tries to recharge.
 one=next(o for o in A.get_all_level_actors() if o.get_actor_label()=='EX-47E 1 | graphite field conversion' and 'PumpExchangeLine' in map(str,o.tags))
 for layer in ('Hide','Marrow','Alloy','Eyes','Feelers'):
  ob=spawn(u.GeometryCacheActor,'Unit One | purchase on the canopy '+layer);attach(ob,one)
  cp=ob.get_geometry_cache_component();gc=load(D+'/GC_Rail_Purchase'+layer);cp.set_geometry_cache(gc);cp.set_cast_shadow(True)
  b=seq.add_possessable(ob);visible(b,[(0,False),(479,True),(557,False)]);sec=b.add_track(u.MovieSceneGeometryCacheTrack).add_section();sec.set_range(479,557);pp=sec.params;pp.geometry_cache_asset=gc;pp.play_rate=1.
  fps=seq.get_tick_resolution();pp.first_loop_start_frame_offset=u.FrameNumber(0);sec.params=pp
 for n,point,col,power in [('return',(-215,998,282),(1,.31,.05),970),('under the jaw',(-406,1058,320),(1,.18,.045),560),('rail',(-251,1021,94),(1,.26,.06),430)]:
  lamp=light('Unit One | '+n,point,col,0,355);lamp.light_component.set_lighting_channels(True,True,False)
  intensity(lamp,[(0,0)]+[(f,power*ramp(f,480,516)*(1-ramp(f,526,544))*(1+.072*math.sin(f*1.27))) for f in range(479,546)])
 for j,at in enumerate((496,508)):
  stress=mesh('Unit One | advancing windshield stress '+str(j),D+'/SM_UnitTwo_Fracture'+str(j));attach(stress,one);stress.static_mesh_component.set_cast_shadow(False)
  visible(seq.add_possessable(stress),[(0,False),(at,True),(SHELTER,False)])
 cab=light('Unit One | unstable dash',(MECH[0][0],MECH[0][1]-62,295),(1,.11,.02),0,175)
 intensity(cab,[(0,0),(479,65),(494,105),(497,11),(502,72),(507,8),(510,108),(516,63),(548,0)])
 from relief_warning_flood import stage as flood_stage
 flood_stage(g,hull)
 from relief_impact_stage import stage as impacts
 char=impacts(g,hull)
 import json
 from pathlib import Path
 crowd_data=json.loads((Path(__file__).resolve().parents[1]/'Source/Relief/WarningPaths.json').read_text())
 assert crowd_data['min_clearance_cm']>4
 for j,size in enumerate(crowd_data['size']):
  def crowd(f,j=j):
   x,y,z,yaw=crowd_data['frames'][max(0,min(len(crowd_data['frames'])-1,round(f)-698))][j]
   a=math.radians(yaw);return ((x,y,z),(-math.sin(a),math.cos(a),0),(0,0,1))
  # At the expanding front the moving performance hands off to its procedural breakup.
  hit=BLAST
  for _ in range(3):
   x,y,z=crowd(hit)[0];hit=BLAST+max(1,round(math.hypot(x-mx,y-my)/79.))
  hit=min(hit,SHELTER-5);last=hit-1
  pos=crowd(698)[0];role=crowd_data['roles'][j]
  from relief_cues import fallen_position
  bodies=[fallen_position(k) for k in range(6)]
  victim=min(bodies,key=lambda p:math.dist(p[:2],pos[:2]));eating=role=='forage' and math.dist(victim[:2],pos[:2])<120
  def intent(f,base=crowd,victim=victim,eating=eating):
   p,fw,up=base(f)
   if eating:fw=(victim[0]-p[0],victim[1]-p[1],0)
   return p,fw,up
  rate=.012 if role=='listen' else .24 if eating else max(.04,crowd_data['rate'][j])
  root=hunter('Unit Two swarm | %02d'%j,pos,698,hit,intent,(j*11)%16,size,rate,feeding=eating)
  # A separate world anchor holds the last gait transform after the performance track ends.
  p,fw,up=crowd(last);anchor=spawn(u.TargetPoint,'Swarm ash anchor %02d'%j,p);rot=orient(fw,up)
  anchor.set_actor_rotation(u.Rotator(roll=rot[0],pitch=rot[1],yaw=rot[2]),False);anchor.set_actor_scale3d(vec(size,size,size))
  char('Pressure front | %02d'%j,anchor,hit,('Hull','Bone','Embers','Dust'))
 from relief_blast_wall import stage as wall_stage
 wall_stage(g,char)
 for k,(x,y,h) in enumerate([(-425,1125,178),(-28,1330,162),(291,1138,143),(578,1700,181)]):
  o=light('Unit Two | sidelight through moving pack '+str(k),(x,y,h),(.22,.42,.49),0,500,(x+15,y-80,70));o.light_component.set_lighting_channels(True,True,False)
  intensity(o,[(0,0),(697,0),(698,360),(BLAST-1,360),(BLAST+2,0)])
 for name,pos,col,q in [('window',(mx+44,my-133,283),(1,.049,.020),560),('across the roof',(mx-128,my+102,441),(.37,.53,.61),1100),('claws on graphite',(mx+206,my-178,211),(.48,.53,.52),1360)]:
  lamp=light('Unit Two | '+name,pos,col,0,620);lamp.light_component.set_lighting_channels(True,True,False)
  keys=[(0,0),(WARNING-1,0),(WARNING,q*.55)]
  for f in range(WARNING+1,BLAST,2):
   ph=(f-WARNING)%24/24;p=(.14+.86*(1-ramp(ph,.32,.58))*ramp(ph,0,.08)) if name=='window' else (.65+.16*math.sin(f*.10))
   keys.append((f,q*p))
  intensity(lamp,keys+[(BLAST+1,0)])
 # Place the explosion in the exchange volume. The pressure front reaches the
 # near grating a few frames after the distant hull has been lost in the light.
 ob=mesh('Reactor | exchange pressure and soot','/Engine/BasicShapes/Cube',(29,1312,243),D+'/M_Rail_ReactorCloud');ob.set_actor_scale3d(vec(30.36,18.02,7.44));ob.static_mesh_component.set_cast_shadow(False)
 visible(seq.add_possessable(ob),[(0,False),(BLAST,True),(SHELTER,False)])
 for j,(dx,dy,h,r,power,lag) in enumerate([(0,-126,265,1350,63000,0),(-360,-430,155,1120,24500,3),(-225,-754,120,1040,12500,7)]):
  o=light('Reactor | reflected flash '+str(j),(mx+dx,my+dy,h),(1,.50 if j==0 else .29,.105),0,r);o.light_component.set_lighting_channels(True,True,False)
  power*=1.28;f=BLAST+lag;intensity(o,[(0,0),(f-1,0),(f,power*.42),(f+2,power),(f+4,power*.47),(f+9,power*.11),(f+17,power*.022),(f+24,power*.009),(SHELTER,0)])
 rng=random.Random(6911)
 for j in range(9):
  # Backlit cabinet skin and bent angle iron briefly cross the advancing flame.
  sheet=mesh('Reactor | cabinet fragment '+str(j),'/Engine/BasicShapes/Cube',material=D+'/M_Rail_OxideBlack')
  p=(mx+rng.uniform(-68,74),my+rng.uniform(-100,32),rng.uniform(170,352))
  vx,vy,vz=rng.uniform(-610,555),rng.uniform(-520,-115),rng.uniform(105,320);spin=rng.uniform(-200,280);born=BLAST+rng.randrange(1,6)
  dims=(rng.uniform(.053,.19),rng.uniform(.10,.36),rng.uniform(.008,.017))
  def debris(t,p=p,vx=vx,vy=vy,vz=vz,spin=spin,born=born,dims=dims):
   h=max(0,t-born/24);return (p[0]+vx*h,p[1]+vy*h,p[2]+vz*h-362*h*h,30+spin*h,-38+spin*.9*h,.41*spin*h,*dims)
  b=sample(sheet,debris,1,born,SHELTER);visible(b,[(0,False),(born,True),(SHELTER,False)])
 for j in range(23):
  ob=mesh('Reactor | hot splinter %02d'%j,'/Engine/BasicShapes/Sphere',material=D+'/M_Line_Flare');ob.static_mesh_component.set_cast_shadow(False)
  born=BLAST+rng.randrange(0,7);dx,dy,dz=rng.uniform(-1100,860),rng.uniform(-1270,470),rng.uniform(150,740);start=(mx+rng.uniform(-80,80),my-68+rng.uniform(-53,54),rng.uniform(132,310))
  def fly(t,born=born,dx=dx,dy=dy,dz=dz,start=start):
   age=max(0,t-born/24);size=max(.0001,.028*(1-ramp(age,.43,1.48)));v=vec(dx,dy,dz-620*age);rot=u.MathLibrary.make_rot_from_z(v)
   return (start[0]+dx*age,start[1]+dy*age,start[2]+dz*age-310*age*age,rot.roll,rot.pitch,rot.yaw,size,size,size*9)
  b=sample(ob,fly,1,born,SHELTER);visible(b,[(0,False),(born,True),(SHELTER,False)])
 # The pressure front overtakes the visible apparatus by distance. In the far wide
 # the dark shapes disappear behind incandescent air and never leak through the soot.
 for ob in A.get_all_level_actors():
  label=ob.get_actor_label()
  if 'PumpExchangeLine' not in map(str,ob.tags):continue
  if label.startswith('Lock keeper ') and ('municipal rescue' in label or 'service carbine' in label):
   idx=int(label.split()[2])
   if idx==0 or 'service carbine' in label:continue
   lost=fallen_contact(idx)
  elif isinstance(ob,u.StaticMeshActor) and label.startswith(('EX-47E ','EX47 | port rotary bearing','EX47 | revolving barrel cluster')):
   lost=SHELTER
  else:continue
  existing=next((b for b in seq.get_bindings() if str(b.get_display_name())==label),None)
  visible(existing if existing is not None else seq.add_possessable(ob),[(0,True),(lost,False)])
 # Switch the photographed practicals and their actual spill together.
 for ob in A.get_all_level_actors():
  label=ob.get_actor_label()
  if not label.startswith('Refuge |') or 'PumpExchangeLine' not in map(str,ob.tags):continue
  light_source=isinstance(ob,u.Light)
  strip='ceiling strip' in label or 'inset tile light' in label
  if not light_source and not strip:continue
  y=ob.get_actor_location().y;offset=0 if y<3150 else 2 if y<3400 else 4
  f=SHELTER+18+offset
  relay=[(0,1),(f-1,1),(f+1,.025),(f+7,.025),(f+10,.64),(f+15,.64),(f+18,.06),(f+31,.06),(f+35,.38),(f+46,.38),(f+49,.12),(f+65,.12),(f+76,.34),(TOTAL-1,.33)]
  if light_source:
   power=ob.light_component.intensity;intensity(ob,[(fr,power*k) for fr,k in relay])
  else:visible(seq.add_possessable(ob),[(fr,k>.19) for fr,k in relay])
  if 'ceiling strip' in label:
   p=ob.get_actor_location().to_tuple()
   def sway(t,p=p,offset=offset):
    d=max(0,t-(SHELTER+offset)/24);s=math.sin(d*12)*math.exp(-1.3*d)
    return (p[0]+3*s,p[1],p[2],1.25*s,2.4*s,0)
   sample(ob,sway,1,SHELTER,TOTAL)
 # The first aftershock is transmitted through the door. Loose black scale falls
 # across the raking amber spill rather than obscuring her expression.
 for j in range(29):
  x0=rng.uniform(-124,104);y0=rng.uniform(2806,2915);z0=rng.uniform(184,295)
  at=SHELTER+rng.randrange(2,25);speed=rng.uniform(400,550);dx=rng.uniform(-29,32);size=rng.uniform(.011,.029)
  ob=mesh('Refuge dust | scale %02d'%j,'/Engine/BasicShapes/Sphere',material=D+'/M_Rail_OxideBlack')
  def dust(t,at=at,p=(x0,y0,z0),speed=speed,size=size,dx=dx):
   v=max(0,t-at/24);return (p[0]+v*dx,p[1]+v*5,max(4,p[2]-speed*v*v),14*v,0,dx*v,size*.72,size*.34,size)
  b=sample(ob,dust,2,at,TOTAL);visible(b,[(0,False),(at,True)])
 rim=light('Door | blue emergency return',(-116,2815,172),(.26,.47,.65),0,292,(-48,2855,115))
 intensity(rim,[(0,0),(SHELTER+9,0),(SHELTER+12,67),(SHELTER+31,58),(SHELTER+45,128),(TOTAL-1,118)])
 def camera(lo,t,v):
  f=t*24
  if lo==274:
   return (kx+201-13*v,ky+153-17*v,181-30*v),(kx+3+50*v,ky+2+22*v,123-51*ramp(f,278,297))
  if lo==WARNING:return (mx+340-85*v,my-885+144*v,260-46*v),(mx-83+42*v,my-19,177+49*v)
  if lo==805:
   # Inside the inner laminate. The near foreground holds the incoming filament and the far cheek of the helmet carries the alarm reflection.
   hit=ramp(f,808,811)*(1-ramp(f,812,822));return (mx-29+2*v-1.6*hit,my-92+2*v-2.0*hit,322+1.6*hit),(mx+2-1.3*hit,my-24,323-1.7*hit)
  if lo==763:
   drive=ramp(f,795,810);release=ramp(f,812,825)
   tremor=sum(gain*math.sin((f-at)*.95+.92)*math.exp(-.30*(f-at)) for at,gain in [(783,1.5),(801,2.65)] if f>=at)
   return (mx+124-14*v+12*drive+1.7*tremor,my-302+11*v+22*drive,307+8*v+1.6*tremor),(mx+3+8*drive-3*release,my-94+30*drive,300+6*v+2*drive)
  if lo==826:
   age=max(0,t-BLAST/24);j=math.sin(age*27)*math.exp(-3.8*age)
   return (-289+27*v+5*j,342-12*v,183+5*j),(mx-53-23*v,my-44,221+2*j)
  if lo==880:
   age=(f-880)/24;wave=math.sin(age*20.)*math.exp(-3.8*age)
   return (-421-13*v,379-7*v,112-5*v+1.9*wave),(-43+18*v,1091+27*v,59+22*v)
  if lo==SHELTER:return (-151+6*v,2832+5*v,25-1.6*v),(-52+2*v,2865+2*v,12+1.2*v)
  age=max(0,t-SHELTER/24);s=(math.sin(age*25)+.37*math.sin(age*39))*math.exp(-1.36*age);steady=ramp(f,SHELTER+32,1079)
  touch=ramp(f,958,1017)
  return (-111+7*steady+3*s,2801+s,147-16*touch+2*s),(-47-5*touch+2*s,2865,137-18*touch)
 return camera
