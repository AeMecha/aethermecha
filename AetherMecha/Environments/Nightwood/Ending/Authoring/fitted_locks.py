"""Dress the two temple locks against the animated bodice independently of the loose hair."""
import unreal as u
from build_assets import B, SETS, load
from geography import N, FLOAT, CLIFF

def install(seq, char, woodland=False):
    actors = u.get_editor_subsystem(u.EditorActorSubsystem)
    editor = u.get_editor_subsystem(u.UnrealEditorSubsystem)
    code = (SETS/'RefluxCity/TheRuby/SensualPrime/Authoring/handoff_cast.py').read_text()
    scope = dict(u=u, UE=editor, A=actors, load=load)
    exec(code[code.index('def bind(seq,obj)'):code.index('def assign(sk,slot,mat)')],scope)
    by_label = {a.get_actor_label(): a for a in actors.get_all_level_actors()}
    perf = B+'/Performance/'
    for layer, coastal_label, speed in [('Mantle','mantle',.81),('Wisps','flyaways',.97)]:
        label = 'Lhaeira | '+ ('woodland '+layer if woodland else 'coastal '+coastal_label)
        original = by_label[label]
        binding = scope['bind'](seq,original)
        for track in binding.find_tracks_by_type(u.MovieSceneVisibilityTrack):
            binding.remove_track(track)
        sec = binding.add_track(u.MovieSceneVisibilityTrack).add_section()
        sec.set_range(0,N)
        ch = sec.get_all_channels()[0]
        ch.set_default(False)
        for f,v in ([(0,False)] if woodland else [(0,False),(FLOAT,True),(CLIFF,False)]):
            ch.add_key(u.FrameNumber(f),v)
        original.set_actor_hidden_in_game(True)
        shader = original.get_component_by_class(u.GroomComponent).get_material(0)
        visible = [(0,True)] if woodland else [(0,True),(FLOAT,False),(CLIFF,True)]
        air = [(0,N,speed,0)] if woodland else [(0,FLOAT,speed,0),(CLIFF,N,speed,0)]
        zones = ([(0,1727,'Forest'),(1727,N,'Dance')] if woodland else
                 [(0,427,'Forest'),(427,2252,'Strand'),(2252,FLOAT,'Tide'),(CLIFF,6096,'Cliff'),
                  (6096,6386,'Reaching'),(6386,7033,'Offshore'),(7033,N,'Lawn')])
        for head, cache, ranges in [('Loose','LooseBreeze',air),('Locks','Front'+zones[0][2],[(a,b,1.,0) for a,b,_ in zones])]:
            gc=scope['groom'](char,seq,label+' | '+head,perf+'GR_Coastal'+head+layer,
                              shader,load(perf+cache+layer+'_strands_cache'),u.Transform(),ranges,visible)
            if woodland:
                gc.set_editor_property('lighting_channels',u.LightingChannels(channel0=False,channel1=False,channel2=True))
            else:
                gc.get_owner().tags=['TidalReach']
            if head=='Locks':
                parent=scope['bind'](seq,gc.get_owner())
                bound=next(b for b in parent.get_child_possessables() if gc in seq.locate_bound_objects(b,editor.get_editor_world()))
                track=bound.find_tracks_by_type(u.MovieSceneGroomCacheTrack)[0]
                schedule={a:z for a,_,z in zones}
                for section in track.get_sections():
                    p=section.get_editor_property('params')
                    p.set_editor_property('groom_cache',load(perf+'Front'+schedule[section.get_start_frame()]+layer+'_strands_cache'))
                    section.set_editor_property('params',p)
