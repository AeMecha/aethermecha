"""The open service door and the sealed observation port beside it."""
import math,unreal as u
from relief_cues import REFUGE_EXIT,TOTAL,ramp
from relief_exit_blocking import position
from relief_crowd_roles import cast_mesh

def build(g):
 mesh,light,sample,visible,anim,skel,spawn,attach,load,intensity,seq,D,B=[g[n] for n in ('mesh','light','sample','visible','anim','skel','spawn','attach','load','intensity','seq','D','B')]
 V=u.Vector;P='/Game/AetherMecha/Cinematics/RefluxCity/SpyderTunnel/Set/';steel=P+'M_Sump_Iron';edge=D+'/M_Rail_OxideBlack';concrete=P+'M_Sump_Concrete';rubber=P+'M_Sump_Cable'
 def box(n,loc,dims,mat):
  obj=mesh('Service exit | '+n,'/Engine/BasicShapes/Cube',loc,mat);obj.set_actor_scale3d(V(*(v/100 for v in dims)));return obj
 def rod(n,a,b,r,mat):
  src,end=V(*a),V(*b);v=end-src;ob=mesh('Service exit | '+n,'/Engine/BasicShapes/Cylinder',((src+end)*.5).to_tuple(),mat)
  ob.set_actor_rotation(u.MathLibrary.make_rot_from_z(v),False);ob.set_actor_scale3d(V(r/50,r/50,v.length()/100));return ob
 # The back wall has two real openings. Glass is sealed into the smaller one.
 for n,x,z,w,h in [('west pier',-200,223,330,450),('port sill',5,57,80,115),('port header',5,318,80,272),('mullion',59,225,28,450),('door girder',158,340,170,224),('east pier',304,225,122,450)]:
  box(n,(x,3833,z),(w,24,h),steel)
 for x in (-36,47):box('rebated window jamb',(x,3821,148),(3.4,7,73),edge)
 for z in (113,183):box('rebated window rail',(5,3821,z),(86,7,4),edge)
 glass=mesh('Service exit | wired glass','/Engine/BasicShapes/Plane',(5,3827,148),D+'/M_Rail_WitnessGlass')
 glass.set_actor_rotation(u.Rotator(roll=90),False);glass.set_actor_scale3d(V(.8,.66,1))
 glass.static_mesh_component.set_cast_shadow(False)
 def yield_wire(n,a,b,flex):
  if not flex:return rod(n,a,b,.18,edge)
  # Both woven strands deform together at the crossing. Each end remains bolted in.
  def point(v,f):
   x,y,z=v;w=math.exp(-((x-8)/17)**2-((z-152)/13)**2)
   load=ramp(f,1140,1166)*(1-ramp(f,1305,1337));spring=0. if f<1330 else .42*math.sin((f-1330)*.59)*math.exp(-.15*(f-1330))
   return V(x+w*.65*load,y-w*(3.1*load+spring),z-w*.42*load)
  cuts=9
  for j in range(cuts):
   p=tuple(v+(e-v)*j/cuts for v,e in zip(a,b));q=tuple(v+(e-v)*(j+1)/cuts for v,e in zip(a,b))
   ob=rod(n,p,q,.19,edge)
   def bend(t,p=p,q=q):
    src,end=point(p,t*24),point(q,t*24);v=end-src;r=u.MathLibrary.make_rot_from_z(v)
    return (*((src+end)*.5).to_tuple(),r.roll,r.pitch,r.yaw,.0038,.0038,(v.length()+.12)/100)
   sample(ob,bend,2,1078,TOTAL)
 for x in (-34,-20,-6,8,22,36):yield_wire('vertical safety wire',(x,3828,115),(x,3828,181),x in (-6,8,22))
 for z in (120,137,154,171):yield_wire('crosswire',(-34,3828,z),(44,3828,z),z in (137,154))
 for x in (-38,48):
  for z in (116,134,163,181):
   rod('retaining pin',(x,3817.2,z),(x,3819,z),.78,steel)
 box('unlit inspection bay',(4,3928,146),(101,10,143),edge)
 for x in (-42,54):box('window reveal',(x,3879,146),(8,85,94),edge)
 for x in (74,242):
  box('door shoe',(x,3831,115),(7,35,230),edge)
  box('compressed weather seal',(x+(3 if x==74 else -3),3820,114),(2.5,3,221),rubber)
 box('lintel',(158,3832,229),(175,33,8),edge)
 box('sill',(158,3834,2.6),(165,32,1.4),steel)
 box('corridor deck',(158,4076,-5),(187,490,15),P+'M_Sump_Paving')
 box('service soffit',(158,4079,236),(189,500,15),concrete)
 for x in (62,254):box('service passage',(x,4076,117),(11,493,237),concrete)
 box('turn beyond threshold',(157,4325,120),(190,13,244),steel)
 for j,y in enumerate((3860,3996,4132,4268)):
  for x in (68,248):box('rib',(x,y,116),(7,11,228),edge)
  box('crown',(158,y,229),(186,11,7),edge)
  if j%2==0:
   box('recessed amber lamp',(247,y+15,158),(4,28,5),D+'/M_Line_Warm')
   light('Service | warm spill '+str(j),(230,y+12,157),(1,.36,.12),105,285)
 for x,z in [(76,201),(77,214),(235,37)]:rod('conduit',(x,3848,z),(x,4314,z),3.2,steel)
 # Pressed panels with folded edges carry the sound past the dry side of the door.
 for j,y in enumerate((3850,3915,3980,4045,4110,4175)):
  panel=box('ceiling panel '+str(j),(125,y,222),(86,62,2.5),edge)
  if j in (2,3):
   def flex(t,y=y,j=j):
    delay=(t*24-(1421+9*(j-2)))/24;load=ramp(delay,0,.34)*(1-ramp(delay,.51,1.12))
    return (125,y,222-.48*load,0,.31*load,0,.86,.62,.025)
   sample(panel,flex,1,1405,TOTAL)
  for side in (-1,1):box('panel seam',(125+44*side,y,223),(2.1,63,4),steel)
  for x in (89,160):rod('captive fastener',(x,y-23,219.7),(x,y-23,222),.85,steel)
  if j==3:
   for k in range(5):
    ob=mesh('Service exit | dust caught in the lamp','/Engine/BasicShapes/Sphere',material=edge)
    def drift(t,k=k):
     f=t*24;v=max(0,min(1,(f-1431-k*1.25)/29));s=.0014+.00027*(k%3)
     return (141+k*2.3+3*v,4043-2*k+2*v,218-103*v*v,0,0,0,s,s,s*1.3)
    binding=sample(ob,drift,1,1428,1478);visible(binding,[(0,False),(1431+k,True),(1474,False)])
 source=spawn(u.AmbientSound,'Service exit | travelling ceiling resonance',(22,3832,163))
 source.audio_component.set_editor_property('auto_activate',False)
 def scrape(t):
  f=t*24;a=ramp(f,1409,1426);b=ramp(f,1421,1462)
  return (22+103*a,3832+213*b,163+58*a,0,0,0)
 sb=sample(source,scrape,1,1407,1467);s=sb.add_track(u.MovieSceneAudioTrack).add_section();s.set_sound(load(D+'/SW_Rail_Ceiling'));s.set_range(1409,1463)
 s.set_override_attenuation(True);s.set_attenuation_settings(load(D+'/ATT_Rail_ServiceDuct'))
 light('Service | grate return in the next bay',(225,4048,177),(.51,.57,.65),83,263,(120,3981,121))
 box('service door slid back',(271,3830,111),(48,13,219),edge)
 box('door indexing light',(247,3817,188),(4,3,13),D+'/M_Rail_ShiftIndicator')
 # The bounce wraps both faces and gives the glove and sleeve distinct values.
 light('Service | light off the passage',(174,3814,174),(.67,.72,.75),52,212,(131,3750,118))
 light('Service | worn lamp above the rail',(57,3747,184),(1,.40,.16),92,245,(129,3753,114))
 light('Service | rim beyond the second door',(85,3898,186),(.29,.48,.60),135,356,(137,3838,105))
 for i in (8,9):
  label='Service exit | '+('last runner' if i==8 else 'shutter survivor')
  o=skel(label,cast_mesh(i),position(i,-.1))
  o.skeletal_mesh_component.set_editor_property('visibility_based_anim_tick_option',u.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
  def route(t,i=i):return (*position(i,t-REFUGE_EXIT/24),0,0,0)
  b=sample(o,route,1,REFUGE_EXIT-12,TOTAL);visible(b,[(0,False),(REFUGE_EXIT-3,True)])
  anim(b,o,[(REFUGE_EXIT-12,TOTAL,D+'/A_Threshold'+str(i))])
 # This is the same cracked ceramic and wet hinged jaw seen at the rail.
 skull=mesh('Inspection bay | cranium',P+'SM_Stalker_Skull');skull.static_mesh_component.set_default_custom_primitive_data_float(0,1)
 def press(t):
  f=t*24;near=ramp(f,1120,1167)*(1-.88*ramp(f,1308,1349));listen=ramp(f,1144,1172)
  return (-15+3*near,3901-12*near,148+3*near,-4+3*near,2-7*near,170-11*listen,.91,.91,.91)
 b=sample(skull,press,1,1078,TOTAL);visible(b,[(0,False),(1078,True)])
 husk=mesh('Inspection bay | shoulder silhouette',P+'SM_Stalker_Husk',(9,-49,-113));attach(husk,skull);visible(seq.add_possessable(husk),[(0,False),(1078,True)])
 jaw=mesh('Inspection bay | hinged jaw',P+'SM_Stalker_Jaw');attach(jaw,skull)
 def breathe(t):
  f=t*24;k=ramp(f,1137,1167)*(1-ramp(f,1315,1348))
  return (0,0,0,-3.+k*(13+2*math.sin((f-1152)*.095)),0,0)
 sample(jaw,breathe,1,1078,TOTAL)
 lattice=mesh('Inspection bay | cranial stitches',D+'/SM_Rail_CranialLattice');attach(lattice,skull)
 for obj in (skull,jaw):
  c=obj.static_mesh_component
  for slot in c.get_material_slot_names():
   k=str(slot).lower()
   if 'ash' in k:c.set_material(c.get_material_index(slot),load(D+'/M_Rail_WeatheredBone'))
   elif k in ('tendon','tongue','throat','gum','gingiva'):c.set_material(c.get_material_index(slot),load(D+'/M_Rail_WetMaroon'))
 for part,parent,mat,offset in [('Fangs',skull,'Mercury',0),('JawFilm',jaw,'JawAlloy',644),('Gingiva',skull,'Gingiva',644)]:
  ob=spawn(u.GeometryCacheActor,'Inspection bay | '+part);attach(ob,parent);c=ob.get_geometry_cache_component();gc=load(D+'/GC_InspectionFeelers' if part=='Fangs' else P+'GC_Crimstalker_'+part)
  c.set_geometry_cache(gc);c.set_material(0,load(P+'M_Stalker_'+mat));c.set_cast_shadow(False);b=seq.add_possessable(ob);visible(b,[(0,False),(1078,True)])
  sec=b.add_track(u.MovieSceneGeometryCacheTrack).add_section();sec.set_range(1078,TOTAL)
  pp=sec.params;pp.geometry_cache_asset=gc;pp.play_rate=1. if part=='Fangs' else .71;rate=seq.get_tick_resolution();pp.first_loop_start_frame_offset=u.FrameNumber(round(offset*rate.numerator/(24*rate.denominator)));sec.params=pp
 for n,p,col,power in [('silver',(-23,3837,161),(.44,.64,.72),7),('fever',(31,3838,144),(.80,.11,.045),6)]:
  o=light('Inspection bay | '+n,p,col,0,98,(6,3853,146));intensity(o,[(0,0),(1122,0),(1140,power*.018),(1159,power*.06),(1177,.03*power),(1317,.03*power),(1337,power*.015),(1356,0)])
