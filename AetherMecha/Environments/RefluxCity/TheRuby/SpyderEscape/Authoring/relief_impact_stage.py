"""Contact, illumination, and the pressure wave on the shelter side of the gate."""
import unreal as u
from relief_breach_stage import mark,breach_camera
from relief_cues import BLAST,SHELTER
def stage(g,hull):
 spawn,mesh,attach,light,intensity,visible,seq,load,D,A=[g[k] for k in ('spawn','mesh','attach','light','intensity','visible','seq','load','D','A')]
 def cache(label,name,lo,hi,pos=(0,0,0),yaw=0,scale=1.,parent=None,rate=1.):
  o=spawn(u.GeometryCacheActor,label,pos)
  if parent:attach(o,parent)
  o.set_actor_relative_rotation(u.Rotator(yaw=yaw),False,False);o.set_actor_relative_scale3d(u.Vector(scale,scale,scale))
  c=o.get_geometry_cache_component();a=load(D+'/'+name);c.set_geometry_cache(a);c.set_cast_shadow(False)
  b=seq.add_possessable(o);visible(b,[(0,False),(lo,True),(hi,False)])
  sec=b.add_track(u.MovieSceneGeometryCacheTrack).add_section();sec.set_range(lo,hi);p=sec.params;p.geometry_cache_asset=a;p.play_rate=rate;sec.params=p
  return o
 x,y,z=mark(1,'eye',609/24)
 # Keep a foreground plane registered to the lunge camera for the short obscured cut.
 veil=mesh('Breach | foreground wash','/Engine/BasicShapes/Plane',material=D+'/M_Rail_NearGlassMist');veil.static_mesh_component.set_cast_shadow(False)
 def splash(t):
  f=t*24;p,target=breach_camera(605,t,max(0,min(1,(f-605)/19)));p=u.Vector(*p);dr=u.Vector(*target)-p;dr=dr/dr.length();pos=p+dr*34
  rot=u.MathLibrary.make_rot_from_z(-dr);return (*pos.to_tuple(),rot.roll,rot.pitch,rot.yaw,.67,.58,1)
 vb=g['sample'](veil,splash,1,605,625);visible(vb,[(0,False),(606,True),(624,False)])
 # The visor catches a practical through two crooked forelimbs just before impact.
 eye=u.Vector(*mark(1,'eye',599/24));source=eye+u.Vector(39,-31,77)
 lamp=light('Breach | visor reflection from the grate',source.to_tuple(),(.64,.73,.77),0,178,eye.to_tuple())
 lamp.light_component.set_editor_property('source_radius',3.4)
 intensity(lamp,[(0,0),(585,0),(588,101),(596,126),(602,73),(607,0)])
 for j in range(2):
  ob=mesh('Breach | forelimb shadow '+str(j),'/Engine/BasicShapes/Cylinder');c=ob.static_mesh_component;c.set_editor_property('render_in_main_pass',False);c.set_editor_property('render_in_depth_pass',False);c.set_cast_shadow(True)
  def shade(t,j=j):
   k=max(0,min(1,(t*24-590-j*2)/14));p=eye+(source-eye)*.55+u.Vector(-17+32*k,-9+j*8,0)
   return (*p.to_tuple(),23+j*11,37+j*14,11+j*24,.053,.047,.22)
  obinding=g['sample'](ob,shade,1,586,608);visible(obinding,[(0,False),(586,True),(608,False)])
 cache('Breach | red across the near visor','GC_LockNine_ImpactSpray',608,624,(x+15,y+12,z-5),-68,.88)
 cache('Unit Two | second metal sensor through the opening','GC_UnitTwo_SecondSensor',764,853,parent=hull)
 cache('Unit Two | near shoulder splash','GC_LockNine_ImpactSpray',809,833,(8,-26,304),167,.77,hull)
 cache('Unit Two | far shoulder splash','GC_LockNine_ImpactSpray',813,837,(-8,-29,315),-26,.60,hull)
 for name,lo,pos,yaw,scale,par in [('Breach | visor mist',608,(x+15,y+12,z-5),-68,1.12,None),('Unit Two | near impact vapor',809,(8,-26,304),167,.88,hull),('Unit Two | far impact vapor',813,(-8,-29,315),-26,.72,hull)]:
  cache(name,'GC_LockNine_ImpactMist',lo,min(624 if par is None else 836,lo+27),pos,yaw,scale,par)
 for number,(pos,target,gain,strokes) in enumerate([
  ((115,984,181),(-177,842,68),3200,(519,534,555)),((-262,1412,161),(35,977,123),4100,(517,533,557))]):
  o=light('Return to line | white discharge '+str(number),pos,(.87,.93,1.),0,840,target)
  o.light_component.set_lighting_channels(True,True,False);o.light_component.set_volumetric_scattering_intensity(.93)
  keys=[(0,0)]
  for f in strokes:keys.extend([(f-1,0),(f,gain),(f+1,gain*.35),(f+3,0)])
  intensity(o,keys)
 for o in A.get_all_level_actors():
  if 'PumpExchangeLine' not in map(str,o.tags) or not o.get_actor_label().startswith(('Rail bounce ','EX47 | sodium quarter ')):continue
  power=o.light_component.intensity
  intensity(o,[(f,power*k) for f,k in [(0,1),(516,1),(519,.72),(520,.07),(527,.07),(529,.63),(532,.63),(534,.02),(547,.02),(551,.40),(554,.40),(556,.025),(562,.025),(570,1)]])
 plane=mesh('Refuge | shallow water at the shutter','/Engine/BasicShapes/Plane',(-57,2850,3.08),D+'/M_Rail_RefugePuddle')
 plane.set_actor_scale3d(u.Vector(2.55,3.2,1));plane.static_mesh_component.set_cast_shadow(False);visible(seq.add_possessable(plane),[(0,False),(SHELTER,True)])
 cache('Refuge | one pressure ripple','GC_LockNine_ShutterRipple',SHELTER,940,(-62,2806,3.36))
 skim=light('Shutter | raking light on the ripple',(-99,2809,45),(.56,.69,.76),0,248,(-50,2860,3))
 intensity(skim,[(0,0),(901,0),(902,73),(918,73),(920,2),(939,2),(940,0)])
 def char(label,root,at,parts):
  hi=min(SHELTER,at+32)
  for part in parts:
   rate={'Hull':2.62,'Bone':1.34,'Embers':1.78,'Dust':1.87}[part]
   o=cache(label+' | '+part,'GC_Arc_'+part,at,hi,parent=root,rate=rate)
   if part=='Bone':
    comp=o.get_geometry_cache_component();comp.set_material(0,load(D+'/M_Rail_HeatStruckBone'));comp.set_default_custom_primitive_data_float(0,at)
 from relief_cues import fallen_position,fallen_contact
 for j in range(6):
  f=fallen_contact(j)
  for part in ('Bone','Ash'):
   o=cache('Fallen keeper %02d | '%j+part,'GC_LockNine_Fallen'+part+str(j),f,min(f+32,SHELTER),fallen_position(j),174+j*2)
   if part=='Bone':o.get_geometry_cache_component().set_default_custom_primitive_data_float(0,f)
 for j,(x,y,z) in enumerate([(-58,-95,265),(77,-10,262),(-125,-16,299),(22,31,382),(132,-11,153)]):
  root=spawn(u.TargetPoint,'Unit Two | thermal contact '+str(j),(x,y,z-58));attach(root,hull)
  root.set_actor_relative_scale3d(u.Vector(.69,.69,.69));char('Canopy cinders %02d'%j,root,BLAST+2+j%2,('Embers','Dust'))
 return char
