"""Check persisted component, timing (including loop seams) and sequence bindings."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import stage_breeze as s
u=s.u
for map_name,paths in ((s.B+'/L_OpeningDream',[s.B+'/Edit/LS_OpeningDream',s.B+'/Edit/LS_OpeningDream_Clean']),(s.B+'/PortraitReview/L_PortraitReview',[s.B+'/PortraitReview/LS_PortraitReview'])):
    assert s.level.load_level(map_name)
    world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
    a=next(x for x in s.actor_sys.get_all_level_actors() if x.get_actor_label()=='Jay | cinematic strand groom')
    g=a.get_component_by_class(u.GroomComponent)
    assert str(a.get_attach_parent_socket_name())==s.bone
    assert not g.get_editor_property('simulation_settings').get_editor_property('solver_settings').get_editor_property('enable_simulation')
    cache=g.get_editor_property('groom_cache')
    assert cache.get_name()=='Jay_SmoothCloudBreeze_guides_cache'
    for path in paths:
        seq=u.load_asset(path);b=next(b for b in seq.get_bindings() if g in seq.locate_bound_objects(b,world))
        tr=b.get_tracks()
        assert len(tr)==1 and isinstance(tr[0],u.MovieSceneGroomCacheTrack)
        sec=tr[0].get_sections()[0]
        assert sec.get_editor_property('params').get_editor_property('groom_cache')==cache
        api=u.LevelSequenceEditorBlueprintLibrary
        assert api.open_level_sequence(seq)
        times=[]
        for frame in (287,288,289,465,466,467,468,469,575,576,577,1360,1817):
            api.set_current_time(frame)
            elapsed=g.get_editor_property('elapsed_time')
            expected=frame/24%12
            assert abs(elapsed-expected)<.005 or abs(elapsed-12+expected)<.005,(frame,elapsed,expected)
            times.append(round(elapsed,4))
        api.close_level_sequence()
        print('BREEZE PLAYBACK VERIFIED',path,times)
