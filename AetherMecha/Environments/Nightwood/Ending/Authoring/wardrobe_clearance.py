"""Play the strand release fitted to the costume in each performance."""
import unreal as u
from build_assets import B,load
from geography import N,FLOAT,CLIFF,RETURN

def apply(seq,groom,layer,woodland=False):
    world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
    binding=next(b for b in seq.get_bindings() if groom in seq.locate_bound_objects(b,world))
    for track in binding.find_tracks_by_type(u.MovieSceneGroomCacheTrack):
        binding.remove_track(track)
    track=binding.add_track(u.MovieSceneGroomCacheTrack)
    speed=.81 if layer=='Mantle' else .97
    water=.65 if layer=='Mantle' else .72
    plan=[(0,N,'Glade',speed,0)] if woodland else [
        (0,FLOAT,'Walk',speed,0),(FLOAT,CLIFF,'Water',water,0),
        (CLIFF,6096,'Cliff',speed,0),(6096,6386,'Reach',1.,0),
        (6386,RETURN,'Cliff',speed,6386-CLIFF),(RETURN,N,'Walk',speed,RETURN-CLIFF)]
    hz=seq.get_tick_resolution()
    for lo,hi,zone,rate,offset in plan:
        mesh=load(B+'/Performance/Silk'+zone+layer+'_strands_cache')
        sec=track.add_section()
        p=sec.get_editor_property('params')
        p.set_editor_property('groom_cache',mesh)
        p.set_editor_property('play_rate',rate)
        phase=(offset/24*rate)%(144/15)
        p.set_editor_property('first_loop_start_frame_offset',u.FrameNumber(round(phase*hz.numerator/hz.denominator)))
        sec.set_editor_property('params',p)
        sec.set_range(lo,hi)
        if lo==0:groom.set_groom_cache(mesh)
