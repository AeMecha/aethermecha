"""Local reflected thermal light, the cab's two recessed practicals and a full-height review lens."""
import unreal as u
from pathlib import Path
L=u.get_editor_subsystem(u.LevelEditorSubsystem);A=u.get_editor_subsystem(u.EditorActorSubsystem);E=u.EditorAssetLibrary
F='/Game/AetherMecha/Environments/RefluxCity/OpeningDream/EX47E_Refined'
assert L.load_level(F+'/L_OpeningDream_EX47E_Refined')
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world();by={a.get_actor_label():a for a in A.get_all_level_actors()}
V=u.Vector;Rot=u.Rotator;sys=by['EX-47E | cooling and cab systems'];car=sys.chassis;snap=u.AttachmentRule.SNAP_TO_TARGET
def get(n,cls):
 a=by.get(n) or A.spawn_actor_from_class(cls,car.get_actor_location());a.set_actor_label(n);a.set_folder_path('Lantern tenements / EX-47E');a.root_component.set_mobility(u.ComponentMobility.MOVABLE);return a
for lamp in sys.get_components_by_class(u.SpotLightComponent):
 p=lamp.get_relative_transform().translation;p.y=-12.3;lamp.set_relative_location(p,False,False)
acc=[]
for side,s in [('Port',-1),('Starboard',1)]:
 for label,mount,p,cd,rad in [('recessed cab wash',car,V(s*44,-21,106),3.15,116.),('shin feed reflection',by['Lantern loader | Shin'+side],V(s*20,-30,-42),2.1,59.),('manifold reflection',car,V(s*52,-55,32),2.1,62.)]:
  a=get('EX-47E | '+side+' '+label,u.PointLight);a.attach_to_actor(mount,'',snap,snap,snap,False);a.root_component.set_relative_location(p,False,False)
  c=a.light_component;c.set_intensity_units(u.LightUnits.CANDELAS);c.set_intensity(cd);c.set_light_color(u.LinearColor(1,.145,.013,1));c.set_attenuation_radius(rad)
  c.set_cast_shadows(label=='recessed cab wash');c.set_volumetric_scattering_intensity(.012);c.set_editor_property('source_radius',4.7)
  if label!='recessed cab wash':acc.append(a)
sys.set_editor_property('circuit_accent_lights',acc)
# Put the auxiliary portrait just before the existing four inspection cuts.
seq=u.load_asset(F+'/LS_EX47E_Inspection');cuts=next(t for t in seq.get_tracks() if isinstance(t,u.MovieSceneCameraCutTrack))
org=V(-5665,9300,-2902);cam=get('EX-47E | EX-47E full height',u.CineCameraActor);pos=org+V(157,-526,168);look=org+V(0,0,207)
cam.set_actor_location_and_rotation(pos,u.MathLibrary.find_look_at_rotation(pos,look),False,False)
cc=cam.get_cine_camera_component();fb=cc.filmback;fb.sensor_width=28;fb.sensor_height=36;cc.filmback=fb;cc.set_editor_property('constrain_aspect_ratio',False)
cc.current_focal_length=37.;cc.current_aperture=7.1;fs=cc.focus_settings;fs.manual_focus_distance=(pos-look).length();cc.focus_settings=fs
binding=next((b for b in seq.get_bindings() if cam in seq.locate_bound_objects(b,world)),None) or seq.add_possessable(cam)
sc=next((s for s in cuts.get_sections() if s.get_start_frame()==807),None) or cuts.add_section();sc.set_range(807,816)
sc.set_camera_binding_id(seq.get_binding_id(binding));seq.set_playback_start(807)
# Retain the bay's warm practicals for the portrait. Prevent the lens from pointing through the haze cards.
for b in seq.get_bindings():
 for t in b.get_tracks():
  if isinstance(t,u.MovieSceneVisibilityTrack) and str(b.get_display_name()) in ('Lantern bay | cross-draft over the lane','Lantern loader | BeamPort','Lantern loader | BeamStarboard'):
   for sec in t.get_sections():sec.set_start_frame(806)
assert E.save_loaded_asset(seq,False) and L.save_current_level()
cfgpath=F+'/MRQ_Portrait';cfg=u.load_asset(cfgpath) if E.does_asset_exist(cfgpath) else E.duplicate_asset(F+'/MRQ_Pass5',cfgpath)
o=cfg.find_setting_by_class(u.MoviePipelineOutputSetting);o.custom_start_frame=807;o.custom_end_frame=816;o.output_resolution=u.IntPoint(1440,1800)
o.output_directory=u.DirectoryPath('/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/EX47E_Refined/Portrait');assert E.save_loaded_asset(cfg,False)
print('EX47 SUCCESS')
