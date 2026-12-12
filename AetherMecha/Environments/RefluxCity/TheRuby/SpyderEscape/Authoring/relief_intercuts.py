"""Photographed reverses in five dressed bays, with distinct behavior and light cues."""
import math
import unreal as u
from relief_story_edit import INTERCUTS
from relief_cues import ramp
from relief_vroid_cast import guard_mesh
def build(g):
 V=u.Vector
 mesh,spawn,attach,sample,skel,anim,seq,light,intensity,load,D,B=[g[k] for k in ('mesh','spawn','attach','sample','skel','anim','seq','light','intensity','load','D','B')]
 P='/Game/AetherMecha/Cinematics/RefluxCity/SpyderTunnel/Set/M_Sump_'
 cuts=seq.add_track(u.MovieSceneCameraCutTrack)
 for shot,(lo,hi,title) in enumerate(INTERCUTS):
  cx=20500+shot*2900;n=hi-lo
  def world(p):return (cx+p[0],p[1],p[2])
  def box(label,p,d,material,rot=0):
   o=mesh(title+' | '+label,'/Engine/BasicShapes/Cube',world(p),material);o.set_actor_scale3d(V(*(v/100 for v in d)));o.set_actor_rotation(u.Rotator(yaw=rot),False);return o
  def lamp(label,p,col,power,radius,keys=None,spot=None):
   o=light(title+' | '+label,world(p),col,power,radius,world(spot) if spot else None);c=o.light_component;c.set_editor_property('source_radius',5.);c.set_editor_property('specular_scale',.45)
   if keys:intensity(o,[(lo+t,v) for t,v in keys])
   return o
  def motion(o,fn):
   def run(t):
    p=fn(t*24-lo);return (*world(p[:3]),*p[3:])
   return sample(o,run,1,lo,hi)
  def beast(name,kind,fn,rate=.7,phase=0,states=None):
   root=spawn(u.TargetPoint,title+' | '+name);motion(root,fn)
   for layer in ('Hide','Marrow','Alloy','Eyes','Feelers'):
    ob=spawn(u.GeometryCacheActor,title+' | '+name+' '+layer);attach(ob,root)
    path=(B+'/Set/GC_Pack_'+layer if kind=='Pack' else D+'/GC_Rail_'+kind+layer)
    co=ob.get_geometry_cache_component();gc=load(path);co.set_geometry_cache(gc);co.set_cast_shadow(True)
    b=seq.add_possessable(ob);tr=b.add_track(u.MovieSceneGeometryCacheTrack)
    for a,z,r,p in states or [(0,n,rate,phase)]:
     sec=tr.add_section();sec.set_range(lo+a,lo+z);pr=sec.params;pr.geometry_cache_asset=gc;pr.play_rate=r;pr.first_loop_start_frame_offset=u.FrameNumber(round(p*1000));sec.params=pr
   return root
  # Heavy piers and their recessed fixtures repeat in perspective, with a clear wet threshold.
  if shot!=4:
   box('sump slab',(0,475,-12),(390,1540,23),P+'Paving')
   for side in (-1,1):
    box('concrete return',(side*192,475,142),(28,1550,312),P+'Iron')
    for k,y in enumerate(range(-200,1200,185)):
     box('cast rib',(side*176,y,146),(12,17,293),D+'/M_Rail_OxideBlack')
     box('socket',(side*165,y,134),(10,24,17),D+'/M_Line_Gunmetal')
     box('recessed lamp',(side*159,y,135),(1.6,13,2.8),D+'/M_Line_Warm')
     if k%2==0:lamp('sconce',(side*151,y,137),(.85,.20,.07),52,270)
    for z in (36,181,208):
     pipe=mesh(title+' | pressure main','/Engine/BasicShapes/Cylinder',world((side*156,468,z)),P+'Iron');pipe.set_actor_scale3d(V(.095,.095,14.5));pipe.set_actor_rotation(u.Rotator(roll=90),False)
   box('end shutter',(0,1175,146),(387,30,310),D+'/M_Rail_OxideBlack')
   for y in (10,380,750,1100):box('overhead beam',(0,y,283),(380,15,27),D+'/M_Line_Gunmetal')
   for k in range(6):box('rail drain',(104+k*5.4,420,.35),(1.6,1320,1.4),D+'/M_Line_Gunmetal')
   lamp('water return',(-106,165,71),(.20,.40,.47),168,505)
  if shot==0:
   ob=skel(title+' | keeper in the near return',guard_mesh(0),world((-45,8,0)));anim(seq.add_possessable(ob),ob,[(lo,hi,D+'/A_Rail_LineInsert')]);ob.set_actor_rotation(u.Rotator(yaw=-6),False)
   def advance(s):return (8-18*ramp(s,22,40)+7*ramp(s,46,62),657-270*ramp(s,18,36)-168*ramp(s,47,62),1,0,0,177,.91,.91,.91)
   beast('listener in the light','Pack',advance,states=[(0,16,.12,0),(16,20,.001,2),(20,37,.86,2),(37,44,.001,0),(44,63,.82,0),(63,68,.001,1)])
   for y,k in ((660,16),(390,38),(218,63)):
    lamp('offscreen discharge',(-101,y-42,130),(.91,.55,.28),0,383,[(0,0),(k-1,0),(k,960),(k+1,511),(k+3,82),(k+5,0)])
   p0,p1,at0,at1=(-27,-90,152),(-24,-81,151),(4,470,104),(1,365,99);lens=34
  elif shot==1:
   g1=skel(title+' | distracted watch',guard_mesh(3),world((-54,353,1)));g1.set_actor_rotation(u.Rotator(yaw=56),False);anim(seq.add_possessable(g1),g1,[(lo,hi,D+'/A_Watch_Breach3')])
   beast('fallen, returning','Recovery',lambda s:(22,233,1,0,0,151,.90,.90,.90),rate=.91)
   lamp('broken maintenance strip',(135,225,83),(.50,.60,.61),520,340,spot=(16,225,36))
   for j in range(8):
    emb=mesh(title+' | nanite '+str(j),'/Engine/BasicShapes/Sphere',material=D+'/M_Line_Warm')
    def spark(s,j=j):
     pulse=math.sin(math.pi*ramp(s,15+3*j,42+3*j))**2;z=.005+.012*pulse
     return (23+j*1.4,213+j*2,16+39*ramp(s,22,74)+j*.5,0,0,0,z,z,z)
    motion(emb,spark)
   p0,p1,at0,at1=(-40,12,40),(-29,28,37),(7,239,39),(21,235,49);lens=42
  elif shot==2:
   for j,(x,y,k) in enumerate([(-70,593,30),(66,689,40),(10,865,48),(139,855,52)]):
    side=-1 if j%2==0 else 1;waiting=side*(153.-j*1.5)
    box('arcade recess '+str(j),(side*147,y-89,90),(89,23,180),P+'Iron');box('flange',(side*147,y-103,170),(96,6,5),D+'/M_Line_Gunmetal')
    def emerge(s,x=x,y=y,k=k,j=j,waiting=waiting):
     a=ramp(s,k-8,n-3);return (waiting+(x-waiting)*a,y-(101+j*18)*a,1.,0,0,163+j*8,.86,.86,.86)
    beast('far arcade '+str(j),'Pack',emerge,states=[(0,k,.001,3*j),(k,n,.51+.06*j,3*j)])
   lamp('plasma afterimage',(14,380,169),(1,.48,.16),0,920,[(0,4600),(7,2100),(20,460),(32,71),(47,14),(70,9)])
   lamp('far rim',(120,716,130),(.50,.56,.54),475,610)
   p0,p1,at0,at1=(-46,9,109),(-41,32,111),(-20,640,90),(1,650,84);lens=38
  elif shot==3:
   for j,(x,y,rz) in enumerate(((-95,305,81),(83,458,12),(18,648,-71))):
    ob=skel(title+' | discarded armor '+str(j),guard_mesh(j),world((x,y,1)));ob.set_actor_rotation(u.Rotator(yaw=rz),False);anim(seq.add_possessable(ob),ob,[(lo,hi,D+'/A_Rail_Still'+str(j))])
   tin=mesh(title+' | torn equipment tin',D+'/SM_Shift_LunchTin',world((-32,160,3)));tin.set_actor_rotation(u.Rotator(roll=84,yaw=31),False)
   for j in range(12):
    jet=mesh(title+' | cold steam '+str(j),'/Engine/BasicShapes/Sphere',material=D+'/M_Rail_ResidualGas')
    def emit(s,j=j):
     q=(s/49+j/12)%1;k=math.sin(math.pi*q)*.29+.001
     return (-147+57*q,250+14*q+4*math.sin(q*9+j),128+37*q,0,0,0,k*1.6,k,k*.8)
    motion(jet,emit)
   beast('at the abandoned kit','Pack',lambda s:(69-32*ramp(s,37,70),420-26*ramp(s,37,70),1,0,0,155,.78,.78,.78),states=[(0,37,.001,4),(37,70,.44,4),(70,n,.001,2)])
   beast('up on the service beam','Pack',lambda s:(-62+42*ramp(s,10,43),536,272,0,180,-82,.70,.70,.70),states=[(0,44,.53,6),(44,n,.001,8)])
   lamp('intermittent ballast',(120,309,156),(.52,.65,.70),0,570,[(0,280),(25,240),(27,25),(31,165),(40,111),(58,180),(85,155)])
   p0,p1,at0,at1=(-99,41,50),(-78,65,55),(-36,234,37),(26,391,62);lens=31
  else:
   hull=mesh(title+' | sealed inner laminate',D+'/SM_Line_SealedHull',world((0,0,0)))
   beast('weight on the jamb','Purchase',lambda s:(0,0,0,0,0,0,1,1,1),rate=.65)
   for j,offset in enumerate([43,62]):
    cr=mesh(title+' | stress '+str(j),D+'/SM_UnitTwo_Fracture'+str(j),world((0,0,0)));v=g['visible'];v(seq.add_possessable(cr),[(0,False),(lo+offset,True)])
   lamp('exterior service lamp',(109,-182,321),(.46,.57,.63),245,260)
   lamp('alarm reflection',(20,-60,312),(1,.12,.025),0,180,[(0,95),(16,130),(21,9),(31,64),(41,8),(49,87),(56,22),(70,79),(81,43)])
   lamp('instrument phosphor',(-14,-51,277),(.14,.62,.59),0,106,[(0,41),(20,13),(22,3),(32,31),(47,5),(75,8)])
   # Keep the sill and the edge of the live instrument panel in the same focal volume as the fingers.
   for j in range(9):
    dash=box('reflected status segment',(22+j*1.47,-68,291+(j%3)*.29),(.70,.48,1.0),D+'/M_Line_Warm')
    g['visible'](seq.add_possessable(dash),[(0,False),(lo,True),(lo+20+j%3,False),(lo+29+j%4,True),(lo+50+j%3,False),(lo+67+j%5,True)])
   p0,p1,at0,at1=(15,-50,298),(17,-53,300),(30,-104,286),(17,-104,299);lens=27
  camera=spawn(u.CineCameraActor,title,world(p0));cc=camera.get_cine_camera_component();fb=cc.filmback;fb.sensor_width=36;fb.sensor_height=20.25;cc.filmback=fb;cc.current_focal_length=lens;cc.current_aperture=6.3
  fs=cc.focus_settings;fs.focus_method=u.CameraFocusMethod.MANUAL;fs.manual_focus_distance=math.dist(p1,at1);cc.focus_settings=fs
  pp=cc.post_process_settings
  for k,v in [('auto_exposure_min_brightness',1.85),('auto_exposure_max_brightness',1.85),('auto_exposure_bias',-.25),('bloom_intensity',.18),('motion_blur_amount',.24),('vignette_intensity',.19),('dynamic_global_illumination_method',u.DynamicGlobalIlluminationMethod.NONE)]:
   pp.set_editor_property('override_'+k,True);pp.set_editor_property(k,v)
  cc.post_process_settings=pp;cc.post_process_blend_weight=1
  def shotcam(s):
   t=ramp(s,0,n-1);p=[a+(b-a)*t for a,b in zip(p0,p1)];at=[a+(b-a)*t for a,b in zip(at0,at1)]
   r=u.MathLibrary.find_look_at_rotation(V(*p),V(*at));return (*p,r.roll,r.pitch,r.yaw)
  binding=motion(camera,shotcam);sec=cuts.add_section();sec.set_range(lo,hi);sec.set_camera_binding_id(seq.get_binding_id(binding))
  mark=u.MovieSceneMarkedFrame();mark.frame_number=u.FrameNumber(lo);mark.label=title;seq.add_marked_frame(mark)
 tr=seq.add_track(u.MovieSceneAudioTrack);tr.set_display_name('Lock Nine | gallery and cockpit perspectives');sec=tr.add_section();sec.set_range(0,hi);sec.set_sound(load(D+'/SW_Rail_Intercuts'))
