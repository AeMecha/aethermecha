"""The shore wind, with the costume-fitted drape kept for the back-float."""
import unreal as u
from build_assets import B, load
from geography import N, FLOAT, CLIFF

def sections(layer, woodland):
    air = 'TidalGuard' + layer + 'air_strands_cache'
    wind = .81 if layer == 'Mantle' else .97
    if woodland:
        return [(0, N, air, wind)]
    return [(0, FLOAT, air, wind),
            (FLOAT, CLIFF, 'SilkWater' + layer + '_strands_cache', .65 if layer == 'Mantle' else .72),
            (CLIFF, N, air, wind)]

def apply(seq, component, layer, woodland=False):
    world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
    binding = next(b for b in seq.get_bindings() if component in seq.locate_bound_objects(b,world))
    for old in binding.find_tracks_by_type(u.MovieSceneGroomCacheTrack):
        binding.remove_track(old)
    track = binding.add_track(u.MovieSceneGroomCacheTrack)
    for start, end, name, speed in sections(layer, woodland):
        cache = load(B+'/Performance/'+name)
        section = track.add_section()
        p = section.get_editor_property('params')
        p.set_editor_property('groom_cache', cache)
        p.set_editor_property('play_rate', speed)
        p.set_editor_property('first_loop_start_frame_offset', u.FrameNumber(0))
        section.set_editor_property('params', p)
        section.set_range(start,end)
        if start == 0:
            component.set_groom_cache(cache)
