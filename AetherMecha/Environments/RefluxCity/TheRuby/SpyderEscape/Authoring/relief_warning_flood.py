"""Broken service mains, a perforated canopy and independent performances at the other bearings."""
import unreal as u,math,random
from relief_cues import SHELTER,BLAST,TOTAL,shunt,ramp
def stage(g,hull):
 seq,spawn,mesh,attach,visible,light,intensity,sample,load,D=[g[k] for k in ('seq','spawn','mesh','attach','visible','light','intensity','sample','load','D')]
 V=u.Vector
 def clip(label,path,par,lo,hi,rate=1.,phase=0):
  ob=spawn(u.GeometryCacheActor,label);attach(ob,par);c=ob.get_geometry_cache_component();asset=load(D+'/'+path)
  c.set_geometry_cache(asset);c.set_cast_shadow(False)
  binding=seq.add_possessable(ob);visible(binding,[(0,False),(lo,True),(hi,False)])
  sec=binding.add_track(u.MovieSceneGeometryCacheTrack).add_section();sec.set_range(lo,hi);p=sec.params;p.geometry_cache_asset=asset;p.play_rate=rate
  tick=seq.get_tick_resolution();p.first_loop_start_frame_offset=u.FrameNumber(round(phase*tick.numerator/(24*tick.denominator)));sec.params=p
  return ob
 for j,(x,y,yaw,size) in enumerate([(196,1565,27,1.),(735,1820,154,1.09),(-490,1488,-24,1.04),(44,2135,-46,.93)]):
  pipe=mesh('Water main %d | torn flange'%j,D+'/SM_LockNine_TornMain',(x,y,0));pipe.set_actor_rotation(u.Rotator(yaw=yaw),False);pipe.set_actor_scale3d(V(size,size,1))
  for n in ('Curtain','Drops','Rings'):
   clip('Water main %d | '%j+n,'GC_BurstMain_'+n,pipe,694,SHELTER,1+j*.025,j*8 if n=='Curtain' else 3+j*8)
  rad=math.radians(yaw);p=(x+77*math.cos(rad),y+77*math.sin(rad),133)
  o=light('Water main %d | reflection on the jet'%j,(p[0]-61,p[1]+41,184),(.37,.57,.72),0,340,p)
  intensity(o,[(0,0),(692,0),(699,328),(865,328),(885,72),(SHELTER,0)])
 # Replace only the glazing slot on Unit Two; all cab instruments, paint and the seated pilot remain registered.
 c=hull.static_mesh_component
 slots=[i for i,s in enumerate(c.static_mesh.static_materials) if str(s.material_slot_name).split('.')[0] in ('Windshield','GlassInner')];assert len(slots)==2
 for ix in slots:c.set_material(ix,load(D+'/M_Rail_RemovedPane'))
 for n,changes in [('IntactPane',[(0,True),(801,False)]),('OpenPane',[(0,False),(801,True),(SHELTER,False)]),('BrokenEdge',[(0,False),(801,True),(SHELTER,False)])]:
  ob=mesh('Unit Two | '+n,D+'/SM_UnitTwo_'+n);attach(ob,hull);ob.static_mesh_component.set_cast_shadow(False);visible(seq.add_possessable(ob),changes)
 # The interior insert carries a soft instrument reflection on the suit and visor.
 mx,my=486,1640
 edge=light('Unit Two | instrument return inside the cab',(mx-23,my-70,324),(.35,.55,.65),0,103,(mx+6,my-20,318))
 intensity(edge,[(0,0),(802,0),(805,58),(810,105),(814,76),(825,49),(826,0)])
 clip('Unit Two | metal sensor through the opening','GC_UnitTwo_ThroughGlass',hull,764,853)
 rng=random.Random(473)
 for i in range(13):
  ob=mesh('Unit Two | inward safety-glass chip '+str(i),D+'/SM_UnitTwo_LaminateChip');attach(ob,hull);ob.static_mesh_component.set_cast_shadow(False)
  a=rng.uniform(0,math.tau);p=(18+7*math.cos(a),-103,303+7*math.sin(a));v=(rng.uniform(-75,83),rng.uniform(85,176),rng.uniform(-12,91));spin=rng.uniform(-370,310);sz=rng.uniform(.26,.71);born=801+i%3
  def fly(t,p=p,v=v,spin=spin,sz=sz,born=born):
   h=max(0,t-born/24);return (p[0]+v[0]*h,p[1]+v[1]*h,p[2]+v[2]*h-390*h*h,spin*h,58+spin*.81*h,spin*.32*h,sz,sz,sz)
  b=sample(ob,fly,1,born,born+17);visible(b,[(0,False),(born,True),(born+16,False)])
 # Outer laminate sheds on the preload blow. Larger slivers eject on the breach.
 for j in range(22):
  strong=j>=7;at=(801 if strong else 783)+(j%3==0)
  chip=mesh('Unit Two | outer laminate spall %02d'%j,D+'/SM_UnitTwo_LaminateChip');attach(chip,hull);chip.static_mesh_component.set_cast_shadow(False)
  angle=rng.uniform(0,math.tau);scale=rng.uniform(.40,1.4) if strong else rng.uniform(.22,.47)
  origin=(18+8*math.cos(angle),-106.,303+8*math.sin(angle));vel=(rng.uniform(-149,133),rng.uniform(-215,-66),rng.uniform(-27,152));spin=rng.uniform(-520,530)
  def eject(t,at=at,p=origin,v=vel,k=scale,a=spin):
   h=max(0,t-at/24);return (p[0]+v[0]*h,p[1]+v[1]*h,p[2]+v[2]*h-410*h*h,26+a*h,49-.68*a*h,19+.48*a*h,k,k*.64,k*.49)
  bind=sample(chip,eject,1,at,at+19);visible(bind,[(0,False),(at,True),(at+18,False)])
 o=light('Unit Two | reflected console on sheared glass',(mx+73,my-157,334),(.78,.86,1.),0,176,(mx+18,my-106,303))
 intensity(o,[(0,0),(782,0),(783,124),(786,13),(789,0),(800,0),(801,255),(803,68),(805,0)])
 # Each animal braces on a separate solid part: opposite shoulder, roof and lower drive housing.
 for name,anchor,fwd,up,size,phase in [('Outer shoulder',(-125,-16,299),(1,0,0),(0,0,1),.66,5),('Dorsal hatch',(22,31,382),(0,0,-1),(0,1,0),.59,28),('Drive housing',(132,-11,153),(-1,0,0),(0,0,1),.62,43)]:
  root=spawn(u.TargetPoint,'Unit Two | '+name);attach(root,hull);r=u.MathLibrary.make_rot_from_yz(V(*fwd),V(*up))
  root.set_actor_relative_rotation(r,False,False);root.set_actor_relative_scale3d(V(size,size,size))
  root.set_actor_relative_location(V(*anchor)-r.quaternion().rotate_vector(V(-65,-86,265)*size),False,False)
  def grip(t,r=r,anchor=anchor,size=size,phase=phase):
   f=t*24;lag=shunt(f-4)-shunt(f);slip=ramp(f,726,737)*(1-ramp(f,749,760))
   twist=u.Rotator(roll=lag*(12 if phase==43 else 7),pitch=lag*5,yaw=lag*(8 if phase==5 else -8)).quaternion()*r.quaternion()
   p=V(*anchor)+V(0,0,-slip*(16 if phase==43 else 3))-twist.rotate_vector(V(-65,-86,265)*size)
   rot=twist.rotator();return (*p.to_tuple(),rot.roll,rot.pitch,rot.yaw,size,size,size)
  sample(root,grip,1,698,BLAST+2)
  for layer in ('Hide','Marrow','Alloy','Eyes','Feelers'):clip('Hull grip '+name+' | '+layer,'GC_UnitTwo_Rake'+layer,root,698,BLAST+2,.65,phase)

