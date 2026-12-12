"""Install the refit on a separate playable version of the approved departure."""
import unreal as u
import gzip,json,math
from pathlib import Path
E=u.EditorAssetLibrary;L=u.get_editor_subsystem(u.LevelEditorSubsystem);A=u.get_editor_subsystem(u.EditorActorSubsystem)
worlds=u.get_editor_subsystem(u.UnrealEditorSubsystem);edit=u.LevelSequenceEditorBlueprintLibrary
root='/Game/AetherMecha/Environments/RefluxCity/OpeningDream/EX47E';prior=root+'_Refined';folder=root+'_Mechanical'
movie='LS_OpeningDream_EX47E_Refined';review='LS_EX47E_Inspection';W=worlds.get_editor_world
V=u.Vector;R=u.Rotator;F=u.FrameNumber
here=Path(__file__).resolve().parent;out=Path('/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/EX47E_Mechanical')
with gzip.open(here.parents[1]/'Source/EX47E_Mechanical/Articulation.json.gz','rt') as fp:motion=json.load(fp)
def save(a):assert E.save_loaded_asset(a,False)
def clone(path,target):
 return u.load_asset(target) if E.does_asset_exist(target) else E.duplicate_asset(path,target)
def cut(s):return next(t for t in s.get_tracks() if isinstance(t,u.MovieSceneCameraCutTrack))
assert L.load_level(prior+'/L_OpeningDream_EX47E_Refined');original={}
positions={a.get_name():a.get_actor_location() for a in A.get_all_level_actors()}
for label in (movie,review):
 s=u.load_asset(prior+'/'+label);idx={}
 for b in s.get_bindings():
  if b.get_parent().is_valid():continue
  a=s.locate_bound_objects(b,W())
  if len(a)==1 and isinstance(a[0],u.Actor):idx[b.get_id().export_text()]=a[0].get_name()
 original[label]=idx
level=folder+'/L_OpeningDream_EX47E_Mechanical'
if not E.does_asset_exist(level):assert u.EditorLoadingAndSavingUtils.save_map(W(),level)
assert L.load_level(level);w=W();allactors=A.get_all_level_actors();actors={a.get_actor_label():a for a in allactors};ids={a.get_name():a for a in allactors}
def asset(n):return u.load_asset(folder+'/Modules/SM_EX47E_'+n)
def part(n):return actors['Lantern loader | '+n]
def ex(n):return actors['EX-47E | '+n]
def component_mesh(c,m):
 c.set_editor_property('override_materials',[]);c.set_static_mesh(asset(m));assert c.static_mesh
for n in ('Carriage','Canopy','ShinGuard'):component_mesh(part(n).static_mesh_component,n)
component_mesh(part('operator visor').static_mesh_component,'Helmet')
for side in ('Port','Starboard'):
 for n in ('Thigh','Shin','Gauntlet','Hand','UpperArm','Foot'):component_mesh(part(n+side).static_mesh_component,n+side)
 component_mesh(part('Lamp'+side).static_mesh_component,'Lamp')
 component_mesh(ex(side+' searchlight pan yoke').static_mesh_component,'Gimbal')
 hand=ex(side+' replaceable gripper');hand.set_editor_property('finger_meshes',[asset('Phalanx'+str(i)) for i in range(3)])
 for c in hand.get_components_by_class(u.StaticMeshComponent):component_mesh(c,'Phalanx'+c.get_name().split('Link')[-1])
 hand.set_grip(.34 if side=='Port' else .39)
 part('Beam'+side).static_mesh_component.set_material(0,u.load_asset(folder+'/Materials/M_EX47E_SearchBeam'))
# Seated Jay retains his scale and the calibrated five point contact with the controls.
sys=ex('cooling and cab systems');assert sys.chassis==part('Carriage')
sys.set_editor_property('fluid_color',u.LinearColor(1,.125,.004,1));sys.set_editor_property('emissive_intensity',4.45)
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
p=V(39.251,-53.394,89.263)
monitor=child_mesh('thermal terminal',part('Carriage'),p,'Monitor')
sys.set_editor_property('monitor_panel',monitor)
sys.set_editor_property('use_searchlight_stops',True)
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
 src=u.load_asset(prior+'/'+label);name='LS_OpeningDream_EX47E_Mechanical' if label==movie else review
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
  if key in motion['648'] and (key.startswith(('Gimbal','Lamp','Spot','Beam')) or key=='HandStarboard'):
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
   if section.get_start_frame()>=840 or section.get_start_frame() in (730,807):t.remove_section(section)
  cab=part('Carriage')
  def shot(label,parent,pos,target,focal,lo,hi):
   binding=camera(label,parent,pos,target,focal);sc=t.add_section();sc.set_range(lo,hi);sc.set_camera_binding_id(seq.get_binding_id(binding))
  shot('cab raised',cab,(187,-480,181),(0,-48,137),33,730,740)
  shot('cab sealed',cab,(162,-316,163),(0,-39,94),40,807,816)
  shot('cab sealed',cab,(162,-316,163),(0,-39,94),40,840,846)
  shot('ground shoes',part('FootStarboard'),(146,-115,47),(0,-14,7),54,846,852)
  shot('elbow and splints',cab,(270,-242,82),(123,-1,57),52,852,858)
  shot('searchlight near stop',cab,(167,-180,192),(89,-24,158),78,858,864)
  shot('from pilot seat',cab,(12,-34,109),(37.2,-49.5,90.6),29,864,870)
  shot('searchlight far stop',cab,(167,-180,192),(89,-24,158),78,951,957)
  seq.set_playback_start(730);seq.set_playback_end(957)
 assert all(seq.locate_bound_objects(b,w) for b in seq.get_bindings());save(seq)
assert L.save_current_level()
for lab,source,lo,hi,size in [('Bay','Bay',696,966,(3840,1608)),('Views','Pass5',816,870,(1280,960)),('Sealed','Pass5',807,816,(1280,960)),('Open','Pass5',730,740,(1280,960)),('Sweep','Pass5',951,957,(1280,960))]:
 cfg=clone(prior+'/MRQ_'+source,folder+'/MRQ_'+lab);o=cfg.find_setting_by_class(u.MoviePipelineOutputSetting)
 o.output_directory=u.DirectoryPath(str(out/lab));o.custom_start_frame=lo;o.custom_end_frame=hi;o.output_resolution=u.IntPoint(*size)
 if lab=='Bay':
  cv=cfg.find_setting_by_class(u.MoviePipelineConsoleVariableSetting)
  for var,value in [('r.LumenScene.SurfaceCache.AtlasSize',2048),('r.Streaming.PoolSize',700),('r.Shadow.Virtual.MaxPhysicalPages',768)]:
   cv.add_or_update_console_variable(var,float(value))
 save(cfg)
print('EX47 SUCCESS',level)
