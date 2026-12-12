"""Install the refit on a separate playable version of the approved departure."""
import unreal as u
import gzip,json
from pathlib import Path
E=u.EditorAssetLibrary;L=u.get_editor_subsystem(u.LevelEditorSubsystem);A=u.get_editor_subsystem(u.EditorActorSubsystem)
worlds=u.get_editor_subsystem(u.UnrealEditorSubsystem);edit=u.LevelSequenceEditorBlueprintLibrary
prior='/Game/AetherMecha/Environments/RefluxCity/OpeningDream/EX47E';folder=prior+'_Refined'
movie='LS_OpeningDream_EX47E';review='LS_EX47E_Inspection';W=worlds.get_editor_world
V=u.Vector;R=u.Rotator;F=u.FrameNumber
here=Path(__file__).resolve().parent;out=Path('/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/EX47E_Refined')
with gzip.open(here.parents[1]/'Source/EX47E_Refined/Articulation.json.gz','rt') as fp:motion=json.load(fp)
def save(a):assert E.save_loaded_asset(a,False)
def clone(path,target):
 return u.load_asset(target) if E.does_asset_exist(target) else E.duplicate_asset(path,target)
def cut(s):return next(t for t in s.get_tracks() if isinstance(t,u.MovieSceneCameraCutTrack))
assert L.load_level(prior+'/L_OpeningDream_EX47E');original={}
positions={a.get_name():a.get_actor_location() for a in A.get_all_level_actors()}
for label in (movie,review):
 s=u.load_asset(prior+'/'+label);idx={}
 for b in s.get_bindings():
  if b.get_parent().is_valid():continue
  a=s.locate_bound_objects(b,W())
  if len(a)==1 and isinstance(a[0],u.Actor):idx[b.get_id().export_text()]=a[0].get_name()
 original[label]=idx
level=folder+'/L_OpeningDream_EX47E_Refined'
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
def translate_z(c,ref,dz):
 if ref.has_default():c.set_default(ref.get_default()+dz)
 for k,r in zip(c.get_keys(),ref.get_keys()):k.set_value(r.get_value()+dz)
for label in (movie,review):
 src=u.load_asset(prior+'/'+label);name=movie+'_Refined' if label==movie else review
 seq=clone(src.get_path_name(),folder+'/'+name)
 for b in list(seq.get_bindings()):
  if b.get_parent().is_valid() or seq.locate_bound_objects(b,w):continue
  fresh=seq.add_possessable(ids[original[label][b.get_id().export_text()]])
  matched=[c for c in cut(seq).get_sections() if c.get_camera_binding_id().export_text()==seq.get_binding_id(b).export_text()]
  b.move_binding_contents(fresh)
  for c in matched:c.set_camera_binding_id(seq.get_binding_id(fresh))
  b.remove()
 cuts=cut(seq).get_sections()
 cams={id.get_camera_binding_id().export_text():id.get_start_frame() for id in cuts if 696<=id.get_start_frame()<966}
 for b in seq.get_bindings():
  if b.get_parent().is_valid():continue
  resolved=seq.locate_bound_objects(b,w)
  if not resolved:continue
  a=resolved[0];n=a.get_actor_label()
  if n.startswith('Lantern loader | '):key=n.split(' | ')[1]
  elif n.endswith(' searchlight pan yoke'):key='Gimbal'+n.split(' | ')[1].split()[0]
  else:key=''
  if key in motion['648'] and key!='Stairs':
   loc,rot,scale=install_track(b,[r[key] for r in motion.values()])
   a.set_actor_location_and_rotation(loc,rot,False,False);a.set_actor_scale3d(scale)
  if label==movie and seq.get_binding_id(b).export_text() in cams:
   f=cams[seq.get_binding_id(b).export_text()];dz=46.5 if f<828 else 4. if f<891 else 16.
   tr=transform_track(b)
   if tr:
    orig=next(bb for bb in src.get_bindings() if original[label].get(bb.get_id().export_text())==a.get_name())
    for sc,s0 in zip(tr.get_sections(),transform_track(orig).get_sections()):translate_z(sc.get_all_channels()[2],s0.get_all_channels()[2],dz)
    a.set_actor_location(positions[a.get_name()]+V(0,0,dz),False,False)
 if label==movie:
  actors['Opening Dream | master sequence'].set_sequence(seq)
  assert len(cuts)==19
 else:
  # Identical lenses, lighting and composition in every revision plate.
  ori=V(-5665,9300,-2902);tar=ori+V(0,0,206)
  for a,o,fl in [('front',(0,-477,210),23.),('three quarter',(263,-402,214),23.),('side',(386,-17,211),17.6),('rear',(8,314,215),16.6)]:
   cam=ex('inspection '+a);pos=ori+V(*o);cam.set_actor_location_and_rotation(pos,u.MathLibrary.find_look_at_rotation(pos,tar),False,False)
   c=cam.get_cine_camera_component();c.current_focal_length=fl
   focus=c.focus_settings;focus.manual_focus_distance=(pos-tar).length();c.focus_settings=focus
  # A stable look at the shin follows the new forward-bending fluid channels.
  cam=ex('shin circulation');cam.root_component.set_relative_location(V(76,-55,41),False,False)
  target=V(16,-23,-43);cam.root_component.set_relative_rotation(u.MathLibrary.find_look_at_rotation(V(76,-55,41),target),False,False)
 assert all(seq.locate_bound_objects(b,w) for b in seq.get_bindings());save(seq)
local=actors.get('Canopy gallery · reflection on the visor')
if local:local.set_actor_location(positions[local.get_name()]+V(0,0,46.5),False,False)
assert L.save_current_level()
for lab,source,lo,hi,size in [('Pass'+str(i),'Inspection',816,840,(1280,960)) for i in range(1,6)]+[('Bay','Bay',696,966,(3840,1608)),('Inspection','Inspection',840,912,(1280,960)),('Display','Display',912,924,(1280,960))]:
 cfg=clone(prior+'/MRQ_'+source,folder+'/MRQ_'+lab);o=cfg.find_setting_by_class(u.MoviePipelineOutputSetting)
 o.output_directory=u.DirectoryPath(str(out/lab));o.custom_start_frame=lo;o.custom_end_frame=hi;o.output_resolution=u.IntPoint(*size);save(cfg)
print('EX47 SUCCESS',level)
