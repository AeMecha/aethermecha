"""Install the three inhabited formations and the departure and eye-match cues in both edits."""
from pathlib import Path
import unreal as u
from photography import shots,lens
from transit import kiln_local_x
from traction import PIVOT,lift
B='/Game/AetherMecha/Environments/RefluxCity/OpeningDream'
E=u.EditorAssetLibrary;A=u.get_editor_subsystem(u.EditorActorSubsystem)
levels=u.get_editor_subsystem(u.LevelEditorSubsystem);V=u.Vector;F=u.FrameNumber
N=1992
def key(ch,f,v):
 ch.add_key(F(f),float(v),interpolation=u.MovieSceneKeyInterpolation.LINEAR)
def cut_camera(seq,actors,i,cuttrack):
 lo,hi,label=shots[i];lo,hi=round(lo*24),round(hi*24)
 p,(pitch,yaw),mm,dist,stop=lens(i,lo/24.)
 cam=actors.get(label)
 if cam is None:
  cam=A.spawn_actor_from_class(u.CineCameraActor,V(*p),u.Rotator(pitch=pitch,yaw=yaw));cam.set_actor_label(label);cam.tags=['OpeningDream'];cam.set_folder_path('Cameras');actors[label]=cam
 cam.set_actor_location_and_rotation(V(*p),u.Rotator(pitch=pitch,yaw=yaw),False,False)
 comp=cam.get_cine_camera_component();film=comp.filmback;film.sensor_width=36.;film.sensor_height=15.075;comp.filmback=film;comp.current_focal_length=mm;comp.current_aperture=stop
 focus=comp.focus_settings;focus.focus_method=u.CameraFocusMethod.MANUAL;focus.manual_focus_distance=dist;comp.focus_settings=focus
 binding=next((b for b in seq.get_bindings() if str(b.get_display_name())==label),None)
 if not binding:
  binding=seq.add_possessable(cam)
  binding.add_track(u.MovieScene3DTransformTrack).add_section()
  child=seq.add_possessable(comp);child.set_parent(binding)
  for name,path in [('CurrentFocalLength','CurrentFocalLength'),('ManualFocusDistance','FocusSettings.ManualFocusDistance')]:
   tr=child.add_track(u.MovieSceneFloatTrack);tr.set_property_name_and_path(name,path);tr.add_section()
 tr=next(t for t in binding.get_tracks() if isinstance(t,u.MovieScene3DTransformTrack));section=tr.get_sections()[0];section.set_range(lo,hi);channels=section.get_all_channels()
 for ch,val in zip(channels,[*p,0.,pitch,yaw,1.,1.,1.]):ch.set_default(val)
 props={}
 for child in binding.get_child_possessables():
  for tr in child.get_tracks():
   if isinstance(tr,u.MovieSceneFloatTrack):
    sec=tr.get_sections()[0];sec.set_range(lo,hi);props[str(tr.get_property_name())]=sec.get_all_channels()[0]
 fc=props['CurrentFocalLength'];fd=props['ManualFocusDistance']
 for ch in [*channels[:6],fc,fd]:
  for k in list(ch.get_keys()):ch.remove_key(k)
 for f in sorted({*range(lo,hi,1 if i in (13,14) else 2),hi}):
  pos,(pt,ay),mm,focus,_=lens(i,f/24);yaw=yaw+(ay-yaw+180.)%360.-180.
  for ch,value in zip(channels[:6],[*pos,0.,pt,yaw]):key(ch,f,value)
  key(fc,f,mm);key(fd,f,focus)
 s=next((s for s in cuttrack.get_sections() if s.get_start_frame()==lo),None)
 if s is None:s=cuttrack.add_section()
 s.set_range(lo,hi);s.set_camera_binding_id(seq.get_binding_id(binding))
def apply():
 assert levels.load_level(B+'/L_OpeningDream')
 actors={a.get_actor_label():a for a in A.get_all_level_actors()}
 def mesh(name,path,folder,p=(0.,0.,0.),mat=None,scale=(1.,1.,1.)):
  a=actors.get(name)
  if a is None:
   a=A.spawn_actor_from_class(u.StaticMeshActor,V(*p));a.set_actor_label(name);a.tags=['OpeningDream'];actors[name]=a
  a.set_folder_path(folder);a.set_actor_enable_collision(False);c=a.static_mesh_component;c.set_mobility(u.ComponentMobility.MOVABLE);c.set_static_mesh(u.load_asset(path))
  a.set_actor_scale3d(V(*scale))
  if mat:c.set_material(0,u.load_asset(B+'/Materials/'+mat));c.set_cast_shadow(False)
  return a
 for name,unit in [('Bellows | lantern tenements','LanternTenements'),('Eastern fault | lift cloister','LiftCloister'),('Old kilns | column archive','KilnArchive')]:
  a=mesh(name,B+'/District/SM_KG_'+unit,'Inhabited flowstone');a.static_mesh_component.set_editor_property('lighting_channels',u.LightingChannels(channel0=True,channel1=True,channel2=False))
 # Gallery spill rakes across the exposed stone above each inhabited shelf.
 for label,pos,aim,cd,color in [
     ('Lantern tenements | gallery spill',(-48.7,95.2,-20.4),(-52.8,101.3,-5.0),1760.,(1.,.54,.28)),
     ('Lift cloister | maintenance wash',(65.2,159.4,-26.1),(66.6,168.,-10.8),1900.,(.43,.64,.79)),
     ('Column archive | stair lighting',(-102.6,194.,-21.7),(-107.1,201.,-6.2),1560.,(.94,.64,.39))]:
  point=V(*(100*v for v in pos));target=V(*(100*v for v in aim))
  a=actors.get(label)
  if a is None:
   a=A.spawn_actor_from_class(u.RectLight,point,u.MathLibrary.find_look_at_rotation(point,target));a.set_actor_label(label);a.tags=['OpeningDream'];actors[label]=a
  a.set_folder_path('Inhabited flowstone');l=a.light_component;l.set_mobility(u.ComponentMobility.MOVABLE);l.set_intensity(cd);l.set_light_color(u.LinearColor(*color,1));l.set_editor_property('source_width',210.);l.set_editor_property('source_height',68.);l.set_attenuation_radius(2570.);l.set_cast_shadows(True);l.set_volumetric_scattering_intensity(.035)
 air=mesh('Canary Exchange | mist along the high galleries','/Engine/BasicShapes/Cube','Cavern weather',(-1040.,10300.,-720.),'M_TerraceAir',(84.,18.,17.))
 air.static_mesh_component.set_editor_property('translucency_sort_priority',1)
 car=actors['Kiln Gate local'];snap=u.AttachmentRule.SNAP_TO_TARGET
 for label,unit in [('Kiln Gate local | fixed heel cup','HeelStop'),('Kiln Gate local | hinged traction tread','TractionTread')]:
  a=mesh(label,B+'/District/SM_KG_'+unit,'Transit / Driving cabs')
  a.attach_to_component(car.root_component,'',snap,snap,snap,False);a.root_component.set_relative_location(V(1617.+PIVOT[0],*PIVOT[1:]),False,False)
  a.static_mesh_component.set_editor_property('lighting_channels',u.LightingChannels(channel0=True,channel1=False,channel2=True))
 tread=a
 eye=actors['Surface vision | Lhaeira'].skeletal_mesh_component;idx=eye.get_material_index('LH_EyeLight');assert idx>=0;eye.set_material(idx,u.load_asset(B+'/Materials/MI_DreamEyeLight'))
 for name in ('LS_OpeningDream','LS_OpeningDream_Clean'):
  seq=u.load_asset(B+'/Edit/'+name);tracks=seq.get_tracks()
  ct=next(tr for tr in tracks if isinstance(tr,u.MovieSceneCameraCutTrack))
  for i in (13,14,10,12,8):cut_camera(seq,actors,i,ct)
  bindings=seq.get_bindings()
  b=next((b for b in bindings if str(b.get_display_name())==tread.get_actor_label()),None) or seq.add_possessable(tread)
  tr=next((tr for tr in b.get_tracks() if isinstance(tr,u.MovieScene3DTransformTrack)),None) or b.add_track(u.MovieScene3DTransformTrack)
  s=tr.get_sections()[0] if tr.get_sections() else tr.add_section();s.set_range(0,N);channels=s.get_all_channels()
  for ch,value in zip(channels,[1617.+PIVOT[0],*PIVOT[1:],0.,0.,0.,1.,1.,1.]):ch.set_default(value)
  for f in [0,*range(1152,1213),N]:key(channels[4],f,lift(f/24))
  bounds=(1152,1344);driver=next(b for b in bindings if str(b.get_display_name())=='Kiln Gate local | operator')
  tr=next(t for t in driver.get_tracks() if isinstance(t,u.MovieSceneSkeletalAnimationTrack))
  for s in list(tr.get_sections()):tr.remove_section(s)
  for lo,hi,clip in [(0,1152,'A_PlatformWait_Operator'),(*bounds,'A_KilnTraction'),(1344,N,'A_PlatformWait_Operator')]:
   s=tr.add_section();s.set_range(lo,hi);params=s.params;params.animation=u.load_asset(B+'/Performance/'+clip);s.params=params
  for b in bindings:
   if str(b.get_display_name()) not in ('Kiln Gate local','Kiln Gate local | vestibule leaves','Crossing to the local'):continue
   tr=next(t for t in b.get_tracks() if isinstance(t,u.MovieScene3DTransformTrack));ch=tr.get_sections()[0].get_all_channels()[0]
   base=next(k.get_value() for k in ch.get_keys() if k.get_time().frame_number.value==1152)
   for f in range(1152,1285,6):key(ch,f,base+kiln_local_x(f/24.)+800.)
  m=next(tr for tr in tracks if isinstance(tr,u.MovieSceneMaterialParameterCollectionTrack)).get_sections()[0];rate=seq.get_tick_resolution()
  m.remove_scalar_parameter('LocalTrainX')
  for f in range(0,N+1,6):m.add_scalar_parameter_key('LocalTrainX',F(round(f*rate.numerator/(rate.denominator*24))),kiln_local_x(f/24),u.MovieSceneKeyInterpolation.LINEAR)
  assert E.save_loaded_asset(seq,False)
 assert levels.save_current_level()
if __name__=='__main__':apply()
