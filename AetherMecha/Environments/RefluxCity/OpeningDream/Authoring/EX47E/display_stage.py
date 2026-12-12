"""Add a pilot-eye inspection of the operating panel at the end of the auxiliary sequence."""
from pathlib import Path
import unreal as u
F='/Game/AetherMecha/Environments/RefluxCity/OpeningDream/EX47E'
L=u.get_editor_subsystem(u.LevelEditorSubsystem);A=u.get_editor_subsystem(u.EditorActorSubsystem);E=u.EditorAssetLibrary
assert L.load_level(F+'/L_OpeningDream_EX47E')
# Mirror U at the sampling point so the panel reads left-to-right for the seated pilot.
mat=u.load_asset(F+'/Materials/M_EX47E_Display');ml=u.MaterialEditingLibrary
tex=ml.get_material_property_input_node(mat,u.MaterialProperty.MP_BASE_COLOR)
if not any(ml.get_inputs_for_material_expression(mat,tex)):
 uv=ml.create_material_expression(mat,u.MaterialExpressionTextureCoordinate)
 fix=ml.create_material_expression(mat,u.MaterialExpressionCustom);fix.set_editor_property('code','return float2(1.-U.x,U.y);');fix.set_editor_property('output_type',u.CustomMaterialOutputType.CMOT_FLOAT2)
 inp=u.CustomInput();inp.set_editor_property('input_name','U');fix.set_editor_property('inputs',[inp])
 assert ml.connect_material_expressions(uv,'',fix,'U') and ml.connect_material_expressions(fix,'',tex,'UVs')
 ml.layout_material_expressions(mat);ml.recompile_material(mat);assert E.save_loaded_asset(mat,False)
seq=u.load_asset(F+'/LS_EX47E_Inspection');V=u.Vector;by={a.get_actor_label():a for a in A.get_all_level_actors()}
label='EX-47E | onboard thermals';car=by['Lantern loader | Carriage'];cam=by.get(label) or A.spawn_actor_from_class(u.CineCameraActor,car.get_actor_location())
cam.set_actor_label(label);cam.set_folder_path('Lantern tenements / EX-47E')
snap=u.AttachmentRule.SNAP_TO_TARGET;cam.attach_to_actor(car,'',snap,snap,snap,False)
c=cam.get_cine_camera_component();pos=V(26.8,-34.4,105.2);look=V(34.6,-56.5,99.5)
cam.root_component.set_relative_location(pos,False,False);cam.root_component.set_relative_rotation(u.MathLibrary.find_look_at_rotation(pos,look),False,False)
fb=c.filmback;fb.sensor_width=36;fb.sensor_height=27;c.filmback=fb;c.set_editor_property('constrain_aspect_ratio',False);c.current_focal_length=17.5;c.current_aperture=4.5
fs=c.focus_settings;fs.manual_focus_distance=(pos-look).length();c.focus_settings=fs
ct=next(t for t in seq.get_tracks() if isinstance(t,u.MovieSceneCameraCutTrack));w=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
b=next((b for b in seq.get_bindings() if cam in seq.locate_bound_objects(b,w)),None) or seq.add_possessable(cam)
sec=next((s for s in ct.get_sections() if s.get_start_frame()==912),None) or ct.add_section();sec.set_range(912,924);sec.set_camera_binding_id(seq.get_binding_id(b));seq.set_playback_end(924)
assert E.save_loaded_asset(seq,False) and L.save_current_level()
path=F+'/MRQ_Display';cfg=u.load_asset(path) if E.does_asset_exist(path) else E.duplicate_asset(F+'/MRQ_Inspection',path)
o=cfg.find_setting_by_class(u.MoviePipelineOutputSetting);o.custom_start_frame=912;o.custom_end_frame=924;o.output_directory=u.DirectoryPath('/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/EX47E/Display')
assert E.save_loaded_asset(cfg,False)
print('EX47 SUCCESS')
