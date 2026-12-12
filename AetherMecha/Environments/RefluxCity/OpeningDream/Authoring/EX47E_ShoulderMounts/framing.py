"""Measure projected bounds of the moving machine throughout the native master camera cut."""
import unreal as u,json,itertools
from pathlib import Path
F='/Game/AetherMecha/Environments/RefluxCity/OpeningDream/EX47E_ShoulderMounts'
L=u.get_editor_subsystem(u.LevelEditorSubsystem);A=u.get_editor_subsystem(u.EditorActorSubsystem);E=u.LevelSequenceEditorBlueprintLibrary
assert L.load_level(F+'/L_OpeningDream_EX47E_ShoulderMounts')
s=u.load_asset(F+'/LS_OpeningDream_EX47E_ShoulderMounts');E.open_level_sequence(s)
actors={a.get_actor_label():a for a in A.get_all_level_actors()}
cam=actors['03c | Through the lantern bay'];lens=cam.get_cine_camera_component()
w=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
ct=next(t for t in s.get_tracks() if isinstance(t,u.MovieSceneCameraCutTrack));active=[sc for sc in ct.get_sections() if sc.get_start_frame()<=828<sc.get_end_frame()]
assert len(active)==1 and active[0].get_end_frame()==891
assert any(cam in s.locate_bound_objects(b,w) and s.get_binding_id(b).export_text()==active[0].get_camera_binding_id().export_text() for b in s.get_bindings())
boxes=[]
for label,a in actors.items():
    if not (label.startswith(('Lantern loader | ','EX-47E | ')) and isinstance(a,(u.StaticMeshActor,u.EX47EHand))):continue
    for c in a.get_components_by_class(u.StaticMeshComponent):
        m=c.static_mesh
        if not m or 'disturbed bay mist' in label or not any(v+'/Modules/' in m.get_path_name() for v in ('EX47E_Industrial','EX47E_Survey','EX47E_ShoulderMounts')):continue
        b=m.get_bounds();pos=b.origin;h=b.box_extent
        corners=[u.Vector(pos.x+i*h.x,pos.y+j*h.y,pos.z+k*h.z) for i,j,k in itertools.product((-1,1),repeat=3)]
        boxes.append((c,corners))
margin=[1.,1.,1.,1.]
for frame in range(828,891):
    E.set_current_time(frame)
    camxf=cam.get_actor_transform()
    sx=lens.current_focal_length/lens.filmback.sensor_width;sy=lens.current_focal_length/lens.filmback.sensor_height
    for component,corners in boxes:
        xf=component.get_world_transform()
        for p in corners:
            v=camxf.inverse_transform_location(xf.transform_location(p))
            assert v.x>0
            x=.5+sx*v.y/v.x;y=.5-sy*v.z/v.x
            margin=[min(a,b) for a,b in zip(margin,(x,1-x,y,1-y))]
print('EX47 FRAMING',len(boxes),'components; left right top bottom margins',margin)
assert min(margin)>.018,margin
out=Path(__file__).resolve().parents[2]/'Source/EX47E_ShoulderMounts/Framing.json'
out.write_text(json.dumps(dict(start=828,end_exclusive=891,component_count=len(boxes),minimum_margins=margin),indent=2)+'\n')
print('EX47 SUCCESS')
