import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from scene import *
def build():
    assert L.load_level(dest+'/L_OpeningDream_KilnFoundry')
    a={x.get_actor_label():x for x in A.get_all_level_actors()}
    seq=duplicate(dest+'/LS_OpeningDream_KilnFoundry',dest+'/LS_KG_Console')
    track=cuttrack(seq)
    for s in list(track.get_sections()):track.remove_section(s)
    snap=u.AttachmentRule.SNAP_TO_TARGET;car=a['Kiln Gate local']
    for label,eye,target,mm,lo,hi in [
        ('Traction desk',(1541,48,211),(1548,76,178),25,1256,1260),
        ('Kiln cab quarter',(1945,-145,231),(1490,0,178),44,1260,1264),
        ('Brake desk',(1541,-48,211),(1548,-76,178),25,1264,1268)]:
        label='Kiln Gate | '+label
        cam=a.get(label) or A.spawn_actor_from_class(u.CineCameraActor,u.Vector())
        cam.set_actor_label(label);cam.set_folder_path('Transit/Inspection')
        cam.attach_to_actor(car,'',snap,snap,snap,False)
        eye,target=u.Vector(*eye),u.Vector(*target);rot=u.MathLibrary.find_look_at_rotation(eye,target)
        cam.root_component.set_relative_location(eye,False,False);cam.root_component.set_relative_rotation(rot,False,False)
        c=cam.get_cine_camera_component();fb=c.filmback;fb.sensor_width=36.;fb.sensor_height=20.25;c.filmback=fb
        c.set_editor_property('constrain_aspect_ratio',False);c.current_focal_length=mm;c.current_aperture=8.
        c.set_editor_property('override_custom_near_clipping_plane',True);c.set_editor_property('custom_near_clipping_plane',.5)
        fs=c.focus_settings;fs.manual_focus_distance=(target-eye).length();c.focus_settings=fs
        bind=next((b for b in seq.get_bindings() if cam in seq.locate_bound_objects(b,world())),None) or seq.add_possessable(cam)
        section=track.add_section();section.set_range(lo,hi);section.set_camera_binding_id(seq.get_binding_id(bind))
    configure('Console',dest+'/MRQ_Platform',1256,1268,(1920,1080));save(seq);assert L.save_current_level()
    print('EX47 SUCCESS inspection')
build()
