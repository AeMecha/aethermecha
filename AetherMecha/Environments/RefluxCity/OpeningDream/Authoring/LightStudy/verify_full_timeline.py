from pathlib import Path
import unreal as u
base='/Game/AetherMecha/Environments/RefluxCity/OpeningDream'
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
ed=u.LevelSequenceEditorBlueprintLibrary
actorsystem=u.get_editor_subsystem(u.EditorActorSubsystem)
us=u.get_editor_subsystem(u.UnrealEditorSubsystem)
def open_cut(directory,suffix):
    assert level.load_level(f'{base}/{directory}/L_OpeningDream_{suffix}')
    world=us.get_editor_world()
    seq=u.load_asset(f'{base}/{directory}/LS_OpeningDream_{suffix}')
    assert all(seq.locate_bound_objects(b,world) for b in seq.get_bindings())
    assert ed.open_level_sequence(seq)
    return seq,{a.get_actor_label():a for a in actorsystem.get_all_level_actors()}
samples=[(816,'03b | Canopy seal'),(1344,'06 | Recognition'),(1608,'07 | The sleeping city')]
def camera_marks(actors):
    result=[]
    for frame,label in samples:
        ed.set_current_time(frame);cam=actors[label];lens=cam.get_cine_camera_component()
        result.append((*cam.get_actor_location().to_tuple(),*cam.get_actor_rotation().to_tuple(),lens.current_focal_length,lens.current_aperture))
    return result
_,first=open_cut('LightStudy','LightStudy');study=camera_marks(first);ed.close_level_sequence()
seq,a=open_cut('CinematicLighting','CinematicLighting')
final=camera_marks(a)
assert max(abs(x-y) for s,f in zip(study,final) for x,y in zip(s,f))<.002,(study,final)
cuts=sorted((s.get_start_frame(),s.get_end_frame()) for t in seq.get_tracks() if isinstance(t,u.MovieSceneCameraCutTrack) for s in t.get_sections())
assert len(cuts)==20 and cuts[0][0]==0 and cuts[-1][1]==1992 and all(b==c for (x,b),(c,y) in zip(cuts,cuts[1:])),cuts
assert a['Opening Dream | master sequence'].get_sequence()==seq
g=a['Jay | cinematic strand groom'].get_component_by_class(u.GroomComponent)
assert str(a['Jay | cinematic strand groom'].get_attach_parent_socket_name())=='J_Bip_C_Head'
assert g.get_editor_property('groom_cache').get_name()=='Jay_SmoothCloudBreeze_guides_cache'
for frame,name,expected,prop in [
    (225,'Blue train window | across his hand',3.05,'intensity'),
    (287,'Blue train window | across his hand',0.,'intensity'),
    (1333,'Transit slit reflected in Jay’s eyes',2.95,'intensity'),
    (1462,'Kiln Gate neon on canopy',215.,'intensity'),(1568,'Kiln Gate neon on canopy',150.,'intensity'),
    (810,'Lantern loader | SpotPort',.06,'volumetric_scattering_intensity'),
    (875,'Lantern loader | SpotPort',1.8,'volumetric_scattering_intensity')]:
    ed.set_current_time(frame);val=a[name].light_component.get_editor_property(prop)
    assert abs(val-expected)<.002,(frame,name,val,expected)
ed.close_level_sequence()
print('FULL TIMELINE VERIFIED',len(cuts),'contiguous cuts, three cameras, groom and seven cues')
