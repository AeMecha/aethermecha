"""Camera and projector spill for the entrance and Jay's recognition shot."""
import json
from pathlib import Path
import unreal as u
from office_picture_edit import edit_frame

SOURCE=Path(__file__).resolve().parents[1]/'Source/Arrival'
DOOR=((1532,271,155),(1589,196,153),31.,3.5)
# Source clock includes the four seconds removed before the doorway.
FACE=[(0,0.),(1109,0.),(1124,2.1),(1143,5.4),(1157,6.2),
      (1172,5.8),(1180,5.7),(1190,6.3),(1209,7.5),(1225,7.7),(1247,7.7)]
RETURN=[(0,22.),(1140,22.),(1156,20.),(1174,16.),(1185,15.6),(1208,20.),(1247,20.)]

def configure_light(lamp):
    c=lamp.light_component
    c.set_light_function_material(None)
    c.set_editor_property('inner_cone_angle',25.)
    c.set_editor_property('outer_cone_angle',40.)
    c.set_editor_property('source_radius',13.)
    c.set_light_color(u.LinearColor(.28,.55,.86,1.))

def apply(seq,actors):
    world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
    def binding(obj):
        return next((b for b in seq.get_bindings() if obj in seq.locate_bound_objects(b,world)),None) or seq.add_possessable(obj)
    def write(ch,rows):
        for key in ch.get_keys():ch.remove_key(key)
        for f,v in rows:
            ch.add_key(u.FrameNumber(edit_frame(f)),v,interpolation=u.MovieSceneKeyInterpolation.LINEAR)
    for name,rows in [('Unit 04 | blue across Jay',FACE),('Unit 04 | image return',RETURN)]:
        actor=actors[name]
        if rows is FACE:configure_light(actor)
        [track]=binding(actor.light_component).find_tracks_by_type(u.MovieSceneFloatTrack)
        write(track.get_sections()[0].get_all_channels()[0],rows)
    cam=actors['The warm doorway'];pos,target,lens,ap=DOOR
    xyz=u.Vector(*pos);rotation=u.MathLibrary.find_look_at_rotation(xyz,u.Vector(*target))
    cam.set_actor_location_and_rotation(xyz,rotation,False,True)
    c=cam.get_cine_camera_component();c.current_focal_length=lens;c.current_aperture=ap
    post=c.post_process_settings;post.set_editor_property('override_auto_exposure_bias',True)
    post.set_editor_property('auto_exposure_bias',-2.08);c.post_process_settings=post
    label='Door jamb | reflected desk light'
    edge=actors.get(label)
    if edge is None:
        editor=u.get_editor_subsystem(u.EditorActorSubsystem)
        edge=editor.spawn_actor_from_class(u.SpotLight,u.Vector(1532,219,177))
        edge.set_actor_label(label);edge.set_folder_path('Service Call/Lighting')
    origin=u.Vector(1532,219,177); aim=u.Vector(1585,154,145)
    edge.set_actor_location_and_rotation(origin,u.MathLibrary.find_look_at_rotation(origin,aim),False,True)
    light=edge.light_component
    light.set_mobility(u.ComponentMobility.MOVABLE);light.set_cast_shadows(False)
    light.set_editor_property('intensity_units',u.LightUnits.CANDELAS)
    light.set_intensity(0.);light.set_editor_property('attenuation_radius',185.)
    light.set_editor_property('inner_cone_angle',34.);light.set_editor_property('outer_cone_angle',57.)
    light.set_editor_property('source_radius',17.);light.set_light_color(u.LinearColor(.88,.69,.57,1.))
    eb=binding(edge)
    lb=next((b for b in eb.get_child_possessables() if light in seq.locate_bound_objects(b,world)),None)
    if lb is None:
        lb=seq.add_possessable(light);lb.set_parent(eb)
    et=next(iter(lb.find_tracks_by_type(u.MovieSceneFloatTrack)),None) or lb.add_track(u.MovieSceneFloatTrack)
    et.set_property_name_and_path('Intensity','Intensity')
    es=next(iter(et.get_sections()),None) or et.add_section()
    es.set_range(0,seq.get_playback_end());write(es.get_all_channels()[0],[(0,0.),(240,0.),(263,3.6),(284,4.5),(299,3.3),(311,0.),(1247,0.)])
    cb=binding(cam)
    lens_bind=next((b for b in cb.get_child_possessables() if c in seq.locate_bound_objects(b,world)),None)
    if lens_bind is None:
        lens_bind=seq.add_possessable(c);lens_bind.set_parent(cb)
    path='FocusSettings.ManualFocusDistance'
    tr=next((t for t in lens_bind.find_tracks_by_type(u.MovieSceneFloatTrack) if str(t.get_property_path())==path),None)
    if tr is None:
        tr=lens_bind.add_track(u.MovieSceneFloatTrack);tr.set_property_name_and_path('ManualFocusDistance',path)
    sec=next(iter(tr.get_sections()),None) or tr.add_section()
    sec.set_range(edit_frame(240),edit_frame(312))
    route=json.loads((SOURCE/'route.json').read_text())['rows'];axis=cam.get_actor_forward_vector()
    rows=[]
    for f in range(240,312):
        x,y,z,yaw,ex,ey,ez,_=route[f]
        eye=u.Rotator(yaw=yaw).quaternion().rotate_vector(u.Vector(ex,ey,ez))+u.Vector(x,y,z)
        rows.append((f,(eye-xyz).dot(axis)))
    fs=c.focus_settings;fs.smooth_focus_changes=False;fs.manual_focus_distance=rows[0][1];c.focus_settings=fs
    write(sec.get_all_channels()[0],rows)
    cue=json.loads((SOURCE/'cues.json').read_text())
    shot=next(row for row in cue['shots'] if row[0]=='The warm doorway')
    shot[3:6]=[lens,ap,-2.08];shot[6:8]=[pos,target]
    (SOURCE/'cues.json').write_text(json.dumps(cue,indent=2))
