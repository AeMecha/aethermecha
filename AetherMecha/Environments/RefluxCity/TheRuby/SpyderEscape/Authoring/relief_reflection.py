"""A fixed waterline insert. Each reflected subject shares the dry subject's pose and plane."""
import unreal as u
from relief_cues import WATER_REPORTS
from relief_vroid_cast import watch_take,guard_mesh
OX=11650
def build(g):
 mesh,light,skel,sample,anim,visible,seq,spawn,attach,load,intensity,D,B=[g[n] for n in ('mesh','light','skel','sample','anim','visible','seq','spawn','attach','load','intensity','D','B')]
 V=u.Vector;first,last=377,427
 def live(o):
  b=seq.add_possessable(o);visible(b,[(0,False),(first-2,True),(last,False)]);return b
 def box(n,p,d,m):
  o=mesh('Waterline | '+n,'/Engine/BasicShapes/Cube',(OX+p[0],p[1],p[2]),m);o.set_actor_scale3d(V(*(k/100 for k in d)));live(o)
 water=mesh('Waterline | meniscus','/Engine/BasicShapes/Plane',(OX,-152,1.1),D+'/M_Rail_RailPuddle');water.set_actor_scale3d(V(5.8,6.6,1));live(water)
 rings=mesh('Waterline | two slow leaks','/Engine/BasicShapes/Plane',(OX-5,23,1.26),D+'/M_Rail_WaterlineRings');rings.set_actor_scale3d(V(2.28,1.66,1));rings.static_mesh_component.set_cast_shadow(False);live(rings)
 for sg in (1,-1):
  plane=spawn(u.TargetPoint,'Waterline | '+('direct set' if sg==1 else 'virtual image'),(OX,0,1.1));plane.set_actor_scale3d(V(1,1,sg))
  for j,(x,y) in enumerate([(-74,64),(46,108),(133,178)]):
   o=skel('Waterline | keeper '+str((sg,j)),guard_mesh(j),(x,y,6.));attach(o,plane);o.set_actor_relative_rotation(u.Rotator(yaw=152+j*8),False,False)
   b=live(o);anim(b,o,[(0,427,watch_take(j))])
   c=o.skeletal_mesh_component;q=u.AttachmentRule.KEEP_RELATIVE;gun=mesh('Waterline | carried prop',D+'/SM_Rail_Issued');gun.attach_to_component(c,'J_Bip_R_Hand',q,q,q,False)
   pose=u.AnimPoseExtensions.get_anim_pose_at_time(load(watch_take(j)),0.,u.AnimPoseEvaluationOptions())
   def bone(n):return u.AnimPoseExtensions.get_bone_pose(pose,'J_Bip_'+n,u.AnimPoseSpaces.WORLD)
   hand=bone('R_Hand');a=bone('R_Middle2').translation;z=bone('L_Middle2').translation;axis=(z-a)/(z-a).length();tr=u.Transform();tr.scale3d=V(*(1/k for k in hand.scale3d.to_tuple()))
   q0=hand.rotation;inv=u.Quat(-q0.x,-q0.y,-q0.z,q0.w);tr.translation=inv.rotate_vector(a-axis*1.4+V(0,0,6.1)-hand.translation)*tr.scale3d;tr.rotation=inv*u.MathLibrary.make_rot_from_yz(axis+V(0,0,-.18),V(0,0,1)).quaternion();gun.set_actor_relative_transform(tr,False,False);live(gun)
   flash=mesh('Waterline | trace of a shot','/Engine/BasicShapes/Sphere',(0,0,0),D+'/M_Rail_HotGas');attach(flash,gun)
   events=WATER_REPORTS[:3] if j==0 else WATER_REPORTS[3:] if j==1 else ()
   def pulse(t,ev=events):
    sz=.17 if round(t*24) in ev else .00001;return (0,78,1.4,0,0,0,sz*.31,sz,sz*.33)
   sample(flash,pulse,1,first-2,last);live(flash)
   o=light('Waterline | report on the gantry',(OX+x-14,y-66,sg*133+1.1),(1,.43,.13),0,315)
   o.light_component.set_editor_property('specular_scale',.08);o.light_component.set_editor_property('source_radius',2.2)
   intensity(o,[(0,0)]+[(f+k,v) for f in events for k,v in [(-1,0),(0,730),(1,88),(2,0)]])
  for x in (-180,228):box('gantry footing',(x,122,sg*22),(25,48,44),D+'/M_Rail_OxideBlack')
  for z in (39,71,105):box('service run',(9,293,sg*z),(590,6,3.6),D+'/M_Rail_OxideBlack')
  box('pipe return',(19,273,sg*118),(168,3.3,1.2),D+'/M_Line_Warm')
  for j,x in enumerate((-240,60,282)):
   box('girder',(x,270,sg*107),(12,19,214),D+'/M_Rail_OxideBlack');box('amber telltale',(x,259,sg*129),(4,2,13),D+'/M_Line_Warm')
  if sg==1:continue
  # A second set of limbs slips between the bodies without breaking the surface.
  claw=spawn(u.TargetPoint,'Waterline | movement behind the keepers');attach(claw,plane)
  sample(claw,lambda t:(-85+111*max(0,min(1,(t*24-391)/33)),82,5.,0,0,-48,.64,.64,.64),1,first-2,last)
  for layer in ('Hide','Marrow','Alloy','Feelers'):
   ob=spawn(u.GeometryCacheActor,'Waterline | submerged silhouette '+layer);attach(ob,claw);gc=load(B+'/Set/GC_Pack_'+layer);ob.get_geometry_cache_component().set_geometry_cache(gc);b=seq.add_possessable(ob);visible(b,[(0,False),(391,True),(last,False)]);sec=b.add_track(u.MovieSceneGeometryCacheTrack).add_section();sec.set_range(391,last);pr=sec.params;pr.geometry_cache_asset=gc;pr.play_rate=.46;sec.params=pr
  for x,y,z,col,pow in [(-92,-73,111,(.26,.51,.65),155),(179,173,117,(.54,.31,.17),100),(51,166,54,(.21,.41,.49),112)]:
   light('Waterline | reflected practical',(OX+x,y,sg*z+1.1),col,pow,340)
 for x,y,z,c,power in [(-139,14,52,(.42,.57,.64),210),(123,121,63,(.78,.35,.15),195),(-8,151,42,(.28,.44,.55),95)]:
  for sg in (1,-1):
   l=light('Waterline | curb bounce',(OX+x,y,sg*z),c,power,245);l.light_component.set_editor_property('specular_scale',.08)
 for x,y,width in [(-74,64,73),(46,108,64),(133,178,93)]:
  box('raised tread at the waterline',(x,y+6,3.0),(width,45,6),D+'/M_Rail_OxideBlack')
  for k in range(-2,3):box('pressed tread',(x+k*11,y+5,6.08),(1.1,42,.45),D+'/M_Line_Gunmetal')
 box('continuous service landing',(0,252,2.45),(430,408,4.9),'/Game/AetherMecha/Cinematics/RefluxCity/SpyderTunnel/Set/M_Sump_Paving')
 box('edge of the sill',(0,49,3.75),(430,3,2.3),D+'/M_Line_Gunmetal')
 wash=light('Waterline | lamp beside the curb',(OX-143,-31,16),(.25,.55,.68),245,335,(OX-20,57,5));wash.light_component.set_editor_property('specular_scale',.23)
 patina=mesh('Waterline | film across the flooded channel','/Engine/BasicShapes/Plane',(OX,-150,1.24),D+'/M_Rail_SurfaceFilm');patina.set_actor_scale3d(V(5.8,6.6,1));patina.static_mesh_component.set_cast_shadow(False);live(patina)
 for x in (-230,175):box('channel coping',(x,-91,3),(20,495,7),D+'/M_Rail_OxideBlack')
 # Near sill and a twisted cable mark the actual surface without obscuring the reflection.
 box('rail edge',(-370,9,10),(28,790,19),D+'/M_Rail_OxideBlack')
def camera():return ((OX+11,-240,13.5),(OX-5,81,1.8))
