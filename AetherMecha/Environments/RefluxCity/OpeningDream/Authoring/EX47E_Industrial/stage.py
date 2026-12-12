"""Install the refit on a separate playable version of the approved departure."""
import unreal as u
import gzip,json,math
from pathlib import Path
E=u.EditorAssetLibrary;L=u.get_editor_subsystem(u.LevelEditorSubsystem);A=u.get_editor_subsystem(u.EditorActorSubsystem)
worlds=u.get_editor_subsystem(u.UnrealEditorSubsystem);edit=u.LevelSequenceEditorBlueprintLibrary
root='/Game/AetherMecha/Environments/RefluxCity/OpeningDream/EX47E';prior=root+'_Cockpit';folder=root+'_Industrial'
movie='LS_OpeningDream_EX47E_Cockpit';review='LS_EX47E_Inspection';W=worlds.get_editor_world
V=u.Vector;R=u.Rotator;F=u.FrameNumber
here=Path(__file__).resolve().parent;out=Path('/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/EX47E_Industrial')
with gzip.open(here.parents[1]/'Source/EX47E_Industrial/Articulation.json.gz','rt') as fp:motion=json.load(fp)
def save(a):assert E.save_loaded_asset(a,False)
def clone(path,target):
 return u.load_asset(target) if E.does_asset_exist(target) else E.duplicate_asset(path,target)
def cut(s):return next(t for t in s.get_tracks() if isinstance(t,u.MovieSceneCameraCutTrack))
assert L.load_level(prior+'/L_OpeningDream_EX47E_Cockpit');original={}
positions={a.get_name():a.get_actor_location() for a in A.get_all_level_actors()}
for label in (movie,review):
 s=u.load_asset(prior+'/'+label);idx={}
 for b in s.get_bindings():
  if b.get_parent().is_valid():continue
  a=s.locate_bound_objects(b,W())
  if len(a)==1 and isinstance(a[0],u.Actor):idx[b.get_id().export_text()]=a[0].get_name()
 original[label]=idx
level=folder+'/L_OpeningDream_EX47E_Industrial'
if not E.does_asset_exist(level):assert u.EditorLoadingAndSavingUtils.save_map(W(),level)
assert L.load_level(level);w=W();allactors=A.get_all_level_actors();actors={a.get_actor_label():a for a in allactors};ids={a.get_name():a for a in allactors}
def asset(n):return u.load_asset(folder+'/Modules/SM_EX47E_'+n)
def part(n):return actors['Lantern loader | '+n]
def ex(n):return actors['EX-47E | '+n]
def component_mesh(c,m):
 c.set_editor_property('override_materials',[]);c.set_static_mesh(asset(m));assert c.static_mesh
deck=actors['Lantern bay | maintenance landing'].static_mesh_component
for slot,name in [('Paving','LandingPlate'),('TreadSteel','ServicePlate')]:
 index=deck.get_material_index(slot);mat=u.load_asset(folder+'/Materials/M_EX47E_'+name)
 assert index>=0 and mat;deck.set_material(index,mat)
for n in ('Carriage','Canopy','ShinGuard'):component_mesh(part(n).static_mesh_component,n)
component_mesh(part('operator visor').static_mesh_component,'Helmet')
for side in ('Port','Starboard'):
 for n in ('Thigh','Shin','Gauntlet','Hand','UpperArm','Foot'):component_mesh(part(n+side).static_mesh_component,n+side)
 for i in range(6):part('Hose'+side+str(i)).static_mesh_component.set_material(0,u.load_asset(folder+'/Materials/M_EX47E_Rubber'))
 component_mesh(part('Lamp'+side).static_mesh_component,'Lamp')
 for key in ('HatchCylinder','HatchRod'):component_mesh(part(key+side).static_mesh_component,key)
 component_mesh(ex(side+' searchlight pan yoke').static_mesh_component,'Gimbal')
 hand=ex(side+' replaceable gripper');hand.set_editor_property('finger_meshes',[asset('Phalanx'+str(i)) for i in range(3)])
 for c in hand.get_components_by_class(u.StaticMeshComponent):component_mesh(c,'Phalanx'+c.get_name().split('Link')[-1])
 hand.set_grip(.34 if side=='Port' else .39)
 part('Beam'+side).static_mesh_component.set_material(0,u.load_asset(folder+'/Materials/M_EX47E_SearchBeam'))
# Seated Jay retains his scale and the calibrated five point contact with the controls.
sys=ex('cooling and cab systems');assert sys.chassis==part('Carriage')
sys.set_editor_property('fluid_color',u.LinearColor(1,.175,.006,1));sys.set_editor_property('emissive_intensity',3.35)
snap=u.AttachmentRule.SNAP_TO_TARGET
def child(name,cls,parent,position):
 a=actors.get(name)
 if not a:
  a=A.spawn_actor_from_class(cls,parent.get_actor_location());a.set_actor_label(name);a.set_folder_path('Lantern tenements / EX-47E')
 a.root_component.set_mobility(u.ComponentMobility.MOVABLE);a.attach_to_actor(parent,'',snap,snap,snap,False)
 a.root_component.set_relative_location(position,False,False);actors[name]=a
 return a
def child_mesh(label,parent,pos,mesh):
 a=child('EX-47E | '+label,u.StaticMeshActor,parent,pos);component_mesh(a.static_mesh_component,mesh)
 a.static_mesh_component.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
 return a
p=V(39.251,-54.394,111.163)
monitor=child_mesh('thermal terminal',part('Carriage'),p,'Monitor')
sys.set_editor_property('monitor_panel',monitor)
sys.set_editor_property('use_searchlight_stops',True)
for light in sys.get_components_by_class(u.SpotLightComponent):
 if str(light.get_name()).endswith('RoofHeadlight'):
  sign=1 if light.get_name().startswith('Starboard') else -1
  light.set_relative_location(V(sign*107.6,-33.1,148.2),False,False);light.set_relative_rotation(R(pitch=-13.,yaw=-90.),False,False)
  light.set_visibility(True);light.set_intensity(76.);light.set_light_color(u.LinearColor(.94,.970,1.))
for sign,side in ((-1,'Port'),(1,'Starboard')):
 light=ex(side+' recessed cab wash');light.root_component.set_relative_location(V(sign*40,-22,133),False,False)
clip=u.load_asset(prior+'/A_Jay_EX47E_Seated');assert clip
part('Pilot').skeletal_mesh_component.set_animation(clip)
for side in ('Port','Starboard'):
 for i in range(3):child_mesh(side+' toe '+str(i+1),part('Foot'+side),V((i-1)*18.2,-24.8,.4),'Toe'+str(i))
def transform_track(b):
 return next((t for t in b.get_tracks() if isinstance(t,u.MovieScene3DTransformTrack)),None)
def install_track(b,rows):
 t=transform_track(b);assert t,b.get_display_name()
 old=t.get_sections()[0];t.remove_section(old);sc=t.add_section();sc.set_range(0,1944);cc=sc.get_all_channels()
 for j,c in enumerate(cc[:9]):
  values=[float(r[j])+(-185. if j==0 else 0.) for r in rows]
  if j in (3,4,5):
   for i in range(1,len(values)):values[i]=values[i-1]+(values[i]-values[i-1]+180)%360-180
  c.set_default(values[0])
  for k,v in enumerate(values):
   if 0<k<len(values)-1 and abs(v-values[k-1])<1e-5 and abs(v-values[k+1])<1e-5:continue
   c.add_key(F(k+648),v,interpolation=u.MovieSceneKeyInterpolation.LINEAR)
 first=rows[0];return V(first[0]-185.,*first[1:3]),R(roll=first[3],pitch=first[4],yaw=first[5]),V(*first[6:9])
for label in (movie,review):
 src=u.load_asset(prior+'/'+label);name='LS_OpeningDream_EX47E_Industrial' if label==movie else review
 seq=clone(src.get_path_name(),folder+'/'+name)
 for b in list(seq.get_bindings()):
  if b.get_parent().is_valid() or seq.locate_bound_objects(b,w):continue
  fresh=seq.add_possessable(ids[original[label][b.get_id().export_text()]])
  matched=[c for c in cut(seq).get_sections() if c.get_camera_binding_id().export_text()==seq.get_binding_id(b).export_text()]
  b.move_binding_contents(fresh)
  for c in matched:c.set_camera_binding_id(seq.get_binding_id(fresh))
  b.remove()
 # Spring-loaded toes hang slightly during swing and settle before first contact.
 for side in ('Port','Starboard'):
  for i in range(3):
   toe=actors['EX-47E | '+side+' toe '+str(i+1)]
   binding=next((b for b in seq.get_bindings() if not b.get_parent().is_valid() and toe in seq.locate_bound_objects(b,w)),None) or seq.add_possessable(toe)
   tr=transform_track(binding) or binding.add_track(u.MovieScene3DTransformTrack)
   for section in tr.get_sections():tr.remove_section(section)
   sc=tr.add_section();sc.set_range(0,1944);ch=sc.get_all_channels()
   for j,v in enumerate([(i-1)*18.2,-24.8,.4,0.,0.,0.,1.,1.,1.]):ch[j].set_default(float(v))
   keys=[]
   for frame,rig in motion.items():
    foot=rig['Foot'+side];roll=math.radians(-foot[3])
    height=foot[2]+2902.-14.*math.cos(roll)+min(-64.*math.sin(roll),34.*math.sin(roll))
    t=max(0.,min(1.,(height-5.)/14.))
    keys.append((-(5.6-.9*abs(i-1))*t*t*(3.-2*t)))
   for k,v in enumerate(keys):
    if k==0 or k==len(keys)-1 or abs(v-keys[k-1])+abs(v-keys[k+1])>0.00001:
     ch[3].add_key(F(k+648),v,interpolation=u.MovieSceneKeyInterpolation.LINEAR)
 for b in seq.get_bindings():
  if b.get_parent().is_valid():continue
  resolved=seq.locate_bound_objects(b,w)
  if not resolved:continue
  a=resolved[0];n=a.get_actor_label()
  key=n.partition(' | ')[2] if n.startswith('Lantern loader | ') else ''
  if n.endswith(' searchlight pan yoke'):key='Gimbal'+n.partition(' | ')[2].split()[0]
  if key=='Pilot':
   for track in b.get_tracks():
    if isinstance(track,u.MovieSceneSkeletalAnimationTrack):
     for section in track.get_sections():
      params=section.params;params.animation=clip;section.params=params
  if key in motion['648'] and (key.startswith(('Gimbal','Lamp','Spot','Beam','Hand','UpperArm','Gauntlet','Thigh','Shin','Foot','Ram','Hose')) or key in ('Pilot','ControlSticks','SwitchHousing','CloseSwitch')):
   loc,rot,scale=install_track(b,[r[key] for r in motion.values()])
   a.set_actor_location_and_rotation(loc,rot,False,False);a.set_actor_scale3d(scale)
  if label==review and n in ['Lantern loader | BeamPort','Lantern loader | BeamStarboard','Lantern bay | cross-draft over the lane']:
   for tr in b.get_tracks():
    if isinstance(tr,u.MovieSceneVisibilityTrack):
     for sc in tr.get_sections():
      ch=sc.get_all_channels()[0]
      for k in ch.get_keys():ch.remove_key(k)
      ch.set_default(False);sc.set_range(648,985)
 cuts=cut(seq).get_sections()
 if label==movie:
  actors['Opening Dream | master sequence'].set_sequence(seq)
  assert len(cuts)==19
  # The first loaded step gets a wide, gently moving full front setup in the master cut.
  name='03c | Through the lantern bay'
  cam=actors.get(name)
  if not cam:
   cam=A.spawn_actor_from_class(u.CineCameraActor,V(-5625,8620,-2750));cam.set_actor_label(name);cam.set_folder_path('Lantern tenements / Cameras')
  cam.root_component.set_mobility(u.ComponentMobility.MOVABLE);actors[name]=cam
  optics=cam.get_cine_camera_component()
  fb=optics.filmback;fb.sensor_width=36.;fb.sensor_height=15.075;optics.filmback=fb
  optics.set_editor_property('constrain_aspect_ratio',False);optics.current_focal_length=17.2;optics.current_aperture=5.6
  fs=optics.focus_settings;fs.manual_focus_distance=632.;optics.focus_settings=fs
  binding=next((x for x in seq.get_bindings() if cam in seq.locate_bound_objects(x,w)),None) or seq.add_possessable(cam)
  track=transform_track(binding) or binding.add_track(u.MovieScene3DTransformTrack)
  for old in track.get_sections():track.remove_section(old)
  section=track.add_section();section.set_range(0,1944);channels=section.get_all_channels()
  for frame,pt,target in [(824,(-5589,8660,-2750),(-5658,9300,-2703)),(850,(-5621,8650,-2748),(-5651,9270,-2702)),(873,(-5659,8619,-2746),(-5669,9241,-2701)),(895,(-5691,8580,-2743),(-5669,9222,-2701))]:
   pos=V(*pt);rot=u.MathLibrary.find_look_at_rotation(pos,V(*target))
   vals=[*pt,rot.roll,rot.pitch,rot.yaw,1.,1.,1.]
   for j,ch in enumerate(channels[:9]):ch.add_key(F(frame),vals[j],interpolation=u.MovieSceneKeyInterpolation.AUTO)
   if frame==824:cam.set_actor_location_and_rotation(pos,rot,False,False)
  hero=next(sc for sc in cuts if sc.get_start_frame()==828 and sc.get_end_frame()==891)
  hero.set_camera_binding_id(seq.get_binding_id(binding))
  def bound(actor):
   return next((key for key in seq.get_bindings() if actor in seq.locate_bound_objects(key,w)),None) or seq.add_possessable(actor)
  # Let the lamps cast strongly on the wet landing. Reduce the air scatter
  # looking directly into them for this one lens; the side shots retain the fog.
  for side in ('Port','Starboard'):
   actor=part('Spot'+side);parent=bound(actor);c=actor.light_component
   sub=next((x for x in parent.get_child_possessables() if c in seq.locate_bound_objects(x,w)),None)
   if sub is None:sub=seq.add_possessable(c);sub.set_parent(parent)
   vtrack=next((tr for tr in sub.get_tracks() if str(tr.get_property_name()).lower()=='volumetricscatteringintensity'),None)
   if vtrack:
    sec=vtrack.get_sections()[0];ch=sec.get_all_channels()[0]
    for key in list(ch.get_keys()):
     if 828<=key.get_time().frame_number.value<891:ch.remove_key(key)
    for t,value in [(828,.27),(890,.27),(891,1.8)]:ch.add_key(F(t),value,interpolation=u.MovieSceneKeyInterpolation.CONSTANT)
   else:
    vtrack=sub.add_track(u.MovieSceneFloatTrack);vtrack.set_property_name_and_path('VolumetricScatteringIntensity','VolumetricScatteringIntensity')
    sec=vtrack.add_section();sec.set_range(828,891);sec.get_all_channels()[0].set_default(.27)
  mist=actors['Lantern bay | cross-draft over the lane'];mtrack=transform_track(bound(mist))
  for old in list(mtrack.get_sections()) if mtrack else []:
   if old.get_start_frame()==828:mtrack.remove_section(old)
  hide_track=next((t for t in bound(mist).get_tracks() if isinstance(t,u.MovieSceneVisibilityTrack)),None) or bound(mist).add_track(u.MovieSceneVisibilityTrack)
  hide_track.set_property_name_and_path('bHidden','bHidden')
  for old in list(hide_track.get_sections()):
   if old.get_start_frame() in (827,828):hide_track.remove_section(old)
  hide=hide_track.add_section();hide.set_range(827,893);vis=hide.get_all_channels()[0];vis.set_default(True)
  for t,v in [(827,True),(828,False),(891,True)]:vis.add_key(F(t),v)
  for name,location,strength,tint,width in [('Lantern bay | salvage gantry bounce',(-5920,8955,-2485),125,(.77,.81,.89),270.),('Lantern bay | amber loading door bounce',(-5370,9280,-2520),83,(1.,.57,.28),150.)]:
   a=actors.get(name)
   if not a:
    a=A.spawn_actor_from_class(u.RectLight,V(*location));a.set_actor_label(name);a.set_folder_path('Lantern tenements / Bay lighting');actors[name]=a
   c=a.light_component;c.set_mobility(u.ComponentMobility.MOVABLE)
   a.set_actor_location_and_rotation(V(*location),u.MathLibrary.find_look_at_rotation(V(*location),V(-5660,9280,-2701)),False,False)
   c.set_attenuation_radius(700.);c.set_source_width(width);c.set_source_height(width*.66);c.set_light_color(u.LinearColor(*tint));c.set_volumetric_scattering_intensity(.01);c.set_intensity(0.)
   parent=bound(a);bb=next((x for x in parent.get_child_possessables() if c in seq.locate_bound_objects(x,w)),None)
   if bb is None:bb=seq.add_possessable(c);bb.set_parent(parent)
   tr=next((x for x in bb.get_tracks() if isinstance(x,u.MovieSceneFloatTrack)),None) or bb.add_track(u.MovieSceneFloatTrack)
   tr.set_property_name_and_path('Intensity','Intensity')
   for sc in tr.get_sections():tr.remove_section(sc)
   sc=tr.add_section();sc.set_range(0,1944);ch=sc.get_all_channels()[0];ch.set_default(0.)
   for t,v in [(0,0.),(827,0.),(828,strength),(890,strength),(891,0.)]:ch.add_key(F(t),v,interpolation=u.MovieSceneKeyInterpolation.CONSTANT)


 else:
  def camera(label,parent,pos,target,focal):
   cam=child('EX-47E | '+label,u.CineCameraActor,parent,V(*pos))
   cam.root_component.set_relative_rotation(u.MathLibrary.find_look_at_rotation(V(*pos),V(*target)),False,False)
   c=cam.get_cine_camera_component();fb=c.filmback;fb.sensor_width=36.;fb.sensor_height=27.;c.filmback=fb
   c.set_editor_property('constrain_aspect_ratio',False);c.current_focal_length=focal;c.current_aperture=8.
   c.set_editor_property('override_custom_near_clipping_plane',True);c.set_editor_property('custom_near_clipping_plane',1.)
   fs=c.focus_settings;fs.manual_focus_distance=(V(*pos)-V(*target)).length();c.focus_settings=fs
   return next((b for b in seq.get_bindings() if cam in seq.locate_bound_objects(b,w)),None) or seq.add_possessable(cam)
  # Carry the established inspection softboxes through the detail views.
  for parent in seq.get_bindings():
   if str(parent.get_display_name()).startswith('EX-47E | inspection'):
    for sub in parent.get_child_possessables():
     for track in sub.get_tracks():
      if isinstance(track,u.MovieSceneFloatTrack):
       for sc in track.get_sections():sc.set_range(730,957)
  t=cut(seq)
  for section in list(t.get_sections()):
   if section.get_start_frame()>=840 or section.get_start_frame() in (730,742,807):t.remove_section(section)
  cab=part('Carriage')
  def shot(label,parent,pos,target,focal,lo,hi):
   binding=camera(label,parent,pos,target,focal);sc=t.add_section();sc.set_range(lo,hi);sc.set_camera_binding_id(seq.get_binding_id(binding))
  shot('cab raised',cab,(187,-480,181),(0,-48,138),33,730,740)
  shot('footwell contact',cab,(25,-65,29),(0,-42,9.6),19.,742,748)
  shot('cab sealed',cab,(162,-316,163),(0,-39,103),40,807,816)
  shot('cab sealed',cab,(162,-316,163),(0,-39,103),40,840,846)
  shot('ground shoes',part('FootStarboard'),(146,-115,47),(0,-14,7),54,846,852)
  shot('elbow and splints',cab,(270,-242,82),(123,-1,57),52,852,858)
  shot('searchlight near stop',cab,(167,-180,192),(89,-24,158),78,858,864)
  shot('from pilot seat',cab,(12,-34,132.5),(37.2,-50.5,112.5),29,864,870)
  landing=actors['Lantern bay | maintenance landing']
  bound=next((b for b in seq.get_bindings() if landing in seq.locate_bound_objects(b,w)),None) or seq.add_possessable(landing)
  vt=next((tr for tr in bound.get_tracks() if isinstance(tr,u.MovieSceneVisibilityTrack)),None) or bound.add_track(u.MovieSceneVisibilityTrack)
  vt.set_property_name_and_path('bHidden','bHidden')
  for sc in list(vt.get_sections()):vt.remove_section(sc)
  sc=vt.add_section();sc.set_range(870,876);sc.get_all_channels()[0].set_default(False)
  shot('port profile',cab,(-371,-5,17),(0,0,1),17.,870,876)
  shot('pilot forward view',cab,(1,-34,129),(5,-103,82),16.,876,882)
  shot('seating and pedals',cab,(-65,-266,99),(0,-20,81),38.,882,888)
  shot('searchlight far stop',cab,(167,-180,192),(89,-24,158),78,951,957)
  seq.set_playback_start(730);seq.set_playback_end(957)
 assert all(seq.locate_bound_objects(b,w) for b in seq.get_bindings());save(seq)
assert L.save_current_level()
for lab,source,lo,hi,size in [('Bay','Bay',696,966,(3840,1608)),('Views','Views',816,888,(1280,960)),('Sealed','Views',807,816,(1280,960)),('Open','Views',730,740,(1280,960)),('Pedals','Views',742,748,(1280,960)),('Sweep','Views',951,957,(1280,960)),('Hero','Bay',853,859,(1536,644))]:
 cfg=clone(prior+'/MRQ_'+source,folder+'/MRQ_'+lab);o=cfg.find_setting_by_class(u.MoviePipelineOutputSetting)
 o.output_directory=u.DirectoryPath(str(out/lab));o.custom_start_frame=lo;o.custom_end_frame=hi;o.output_resolution=u.IntPoint(*size)
 aa=cfg.find_setting_by_class(u.MoviePipelineAntiAliasingSetting)
 if aa:
  aa.temporal_sample_count=max(aa.temporal_sample_count,6 if lab=='Bay' else 8)
 cv=cfg.find_setting_by_class(u.MoviePipelineConsoleVariableSetting)
 cv.add_or_update_console_variable('r.TemporalAASamples',16.)
 if lab=='Bay':
  cv=cfg.find_setting_by_class(u.MoviePipelineConsoleVariableSetting)
  for var,value in [('r.LumenScene.SurfaceCache.AtlasSize', 1024), ('r.Streaming.PoolSize', 360), ('r.Shadow.Virtual.MaxPhysicalPages', 384), ('r.RenderTargetPoolMin', 96), ('r.Streaming.FullyLoadUsedTextures', 0), ('r.Nanite.Streaming.StreamingPoolSize', 96)]:
   cv.add_or_update_console_variable(var,float(value))
 save(cfg)
print('EX47 SUCCESS',level)
