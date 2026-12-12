"""Native inspection views. The film itself keeps its original camera cuts."""
from pathlib import Path
import unreal as u
def build():
    p='/Game/AetherMecha/Environments/RefluxCity/OpeningDream/EX47E_DeckFit'
    out=Path('/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/EX47E_DeckFit')
    V=u.Vector
    E=u.EditorAssetLibrary;L=u.get_editor_subsystem(u.LevelEditorSubsystem);A=u.get_editor_subsystem(u.EditorActorSubsystem)
    assert L.load_level(p+'/L_OpeningDream_EX47E_DeckFit')
    w=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
    actors={a.get_actor_label():a for a in A.get_all_level_actors()}
    def dup(src,key):
        return u.load_asset(p+'/'+key) if E.does_asset_exist(p+'/'+key) else E.duplicate_asset(p+'/'+src,p+'/'+key)
    seq=dup('LS_OpeningDream_EX47E_DeckFit','LS_EX47E_CockpitMounts')
    t=next(t for t in seq.get_tracks() if isinstance(t,u.MovieSceneCameraCutTrack))
    for c in list(t.get_sections()):t.remove_section(c)
    cab=actors['Lantern loader | Carriage'];snap=u.AttachmentRule.SNAP_TO_TARGET
    for key,parent,eye,target,mm,roll,lo,hi in [
        ('port bearing seat',cab,(-169,-114,217),(-104,-7,174),44,0,727,730),
        ('starboard bearing seat',cab,(168,-37,186),(104,-7,166),34,0,730,733),
        ('pilot workwear',cab,(-26,-144,117),(0,-22,107),37,0,733,736),
        ('control grips',cab,(-16,-106,97),(1,-25,87),35,0,736,739),
        ('recessed cabin light',cab,(7,-93,115),(43,-10,127),38,0,739,742),
        ('header demister',cab,(29,-34,119),(23,-11,151),54,0,742,745)]:
        name='EX-47E | detail '+key.lower()
        cam=actors.get(name) or A.spawn_actor_from_class(u.CineCameraActor,V())
        cam.set_actor_label(name);cam.set_folder_path('EX-47E / Inspection')
        cam.attach_to_actor(parent,'',snap,snap,snap,False)
        eye,target=V(*eye),V(*target);rot=u.MathLibrary.find_look_at_rotation(eye,target);rot.roll=roll
        cam.root_component.set_relative_location(eye,False,False);cam.root_component.set_relative_rotation(rot,False,False)
        c=cam.get_cine_camera_component();fb=c.filmback;fb.sensor_width=36.;fb.sensor_height=20.25;c.filmback=fb
        c.set_editor_property('constrain_aspect_ratio',False);c.current_focal_length=mm;c.current_aperture=8.
        c.set_editor_property('override_custom_near_clipping_plane',True);c.set_editor_property('custom_near_clipping_plane',.5)
        fs=c.focus_settings;fs.manual_focus_distance=(eye-target).length();c.focus_settings=fs
        b=next((b for b in seq.get_bindings() if cam in seq.locate_bound_objects(b,w)),None) or seq.add_possessable(cam)
        sc=t.add_section();sc.set_range(lo,hi);sc.set_camera_binding_id(seq.get_binding_id(b))
    cfg=dup('MRQ_CabinFinish','MRQ_MountDetail');o=cfg.find_setting_by_class(u.MoviePipelineOutputSetting)
    o.custom_start_frame=727;o.custom_end_frame=745;o.output_resolution=u.IntPoint(1920,1080)
    o.output_directory=u.DirectoryPath(str(out/'MountDetail'))
    for item in (seq,cfg):assert E.save_loaded_asset(item,False)
    assert L.save_current_level()
    print('EX47 SUCCESS fixed inspection views')
build()
import gc
gc.collect()
