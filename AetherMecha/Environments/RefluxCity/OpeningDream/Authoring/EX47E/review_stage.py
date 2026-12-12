"""Four neutral turntable angles plus a tracking insert on the shin's forward return line."""
import unreal as u
from pathlib import Path
E=u.EditorAssetLibrary;L=u.get_editor_subsystem(u.LevelEditorSubsystem);A=u.get_editor_subsystem(u.EditorActorSubsystem)
F='/Game/AetherMecha/Environments/RefluxCity/OpeningDream/EX47E'
assert L.load_level(F+'/L_OpeningDream_EX47E')
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
review=u.load_asset(F+'/LS_EX47E_Inspection');V=u.Vector;origin=V(-5665,9300,-2902)
actors={a.get_actor_label():a for a in A.get_all_level_actors()}
def who(n):return actors['EX-47E | '+n]
ct=next(t for t in review.get_tracks() if isinstance(t,u.MovieSceneCameraCutTrack))
for label in ['front','three quarter','rear','side']:
 cam=who('inspection '+label);cc=cam.get_cine_camera_component();cc.current_focal_length=14.0 if label=='side' else 16.5 if label=='rear' else 20.
 cc.set_editor_property('constrain_aspect_ratio',False)
for b in review.get_bindings():
 if not b.get_parent().is_valid():continue
 resolved=review.locate_bound_objects(b.get_parent(),world)
 if not resolved or not isinstance(resolved[0],u.RectLight):continue
 label=resolved[0].get_actor_label().split('inspection ')
 if len(label)!=2:continue
 strength={'key':55.,'rim':85.,'fill':14.}[label[-1]]
 b.get_tracks()[0].get_sections()[0].get_all_channels()[0].set_default(strength)
# A fixed camera relative to the leg lets the motion of the fluid be seen against its collars.
label='EX-47E | shin circulation'
cam=actors.get(label) or A.spawn_actor_from_class(u.CineCameraActor,origin)
cam.set_actor_label(label);cam.set_folder_path('Lantern tenements / EX-47E')
snap=u.AttachmentRule.SNAP_TO_TARGET
cam.attach_to_actor(actors['Lantern loader | ShinStarboard'],'',snap,snap,snap,False)
pos=V(87,-31,36);target=V(24,-10,-44)
cam.root_component.set_relative_location(pos,False,False);cam.root_component.set_relative_rotation(u.MathLibrary.find_look_at_rotation(pos,target),False,False)
cc=cam.get_cine_camera_component();fb=cc.filmback;fb.sensor_width=36;fb.sensor_height=27;cc.filmback=fb
cc.set_editor_property('constrain_aspect_ratio',False);cc.current_focal_length=42.;cc.current_aperture=6.3
focus=cc.focus_settings;focus.manual_focus_distance=(pos-target).length();cc.focus_settings=focus
bb=next((b for b in review.get_bindings() if cam in review.locate_bound_objects(b,world)),None) or review.add_possessable(cam)
sec=next((s for s in ct.get_sections() if s.get_start_frame()==840),None) or ct.add_section()
sec.set_range(840,912);sec.set_camera_binding_id(review.get_binding_id(bb));review.set_playback_end(912)
# Omit the photographic haze cards for the four silhouette studies and the material insert.
for n in ['Lantern bay | cross-draft over the lane','Lantern loader | BeamPort','Lantern loader | BeamStarboard']:
 a=actors[n];bound=next((b for b in review.get_bindings() if a in review.locate_bound_objects(b,world)),None) or review.add_possessable(a)
 vt=next((t for t in bound.get_tracks() if isinstance(t,u.MovieSceneVisibilityTrack)),None) or bound.add_track(u.MovieSceneVisibilityTrack)
 vt.set_property_name_and_path('bHidden','bHidden')
 for sc in list(vt.get_sections()):vt.remove_section(sc)
 sc=vt.add_section();sc.set_range(814,913);sc.get_all_channels()[0].set_default(False)
assert E.save_loaded_asset(review,False) and L.save_current_level()
for lab in ('Inspection','Bay'):
 cfg=u.load_asset(F+'/MRQ_'+lab);o=cfg.find_setting_by_class(u.MoviePipelineOutputSetting)
 c=cfg.find_setting_by_class(u.MoviePipelineConsoleVariableSetting)
 if lab=='Inspection':o.custom_end_frame=912
 for name,value in {'r.HairStrands.Strands':0,'r.Shadow.Virtual.MaxPhysicalPages':1024,'r.Streaming.PoolSize':1200,'r.RenderTargetPoolMin':170,'r.VolumetricFog.GridPixelSize':8,'r.VolumetricFog.GridSizeZ':96}.items():c.add_or_update_console_variable(name,float(value))
 assert E.save_loaded_asset(cfg,False)
print('EX47 SUCCESS')
