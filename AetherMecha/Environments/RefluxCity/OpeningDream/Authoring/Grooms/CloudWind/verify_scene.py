from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import cloud_stage as s
u=s.u
for map_name,seq_names in ((s.B+'/L_OpeningDream',[s.B+'/Edit/LS_OpeningDream',s.B+'/Edit/LS_OpeningDream_Clean']),(s.B+'/PortraitReview/L_PortraitReview',[s.B+'/PortraitReview/LS_PortraitReview'])):
    assert s.level.load_level(map_name)
    world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
    by={a.get_actor_label():a for a in s.actors.get_all_level_actors()}
    sk=by['Jay | before Reflux'].skeletal_mesh_component
    comp=by['Jay | cinematic strand groom'].get_component_by_class(u.GroomComponent)
    groom=comp.get_editor_property('groom_asset')
    assert groom.get_path_name().endswith('GR_Jay_CloudLayers.GR_Jay_CloudLayers')
    assert comp.get_editor_property('binding_asset').get_name()=='GB_Jay_CloudLayers'
    for slot in ('JayPre_Lock','JayPre_Hair'):assert sk.get_material(sk.get_material_index(slot)).get_name()=='M_CloudCardMask'
    for name in seq_names:
        seq=u.load_asset(name)
        assert u.LevelSequenceEditorBlueprintLibrary.open_level_sequence(seq)
        bounds=[b for b in seq.get_bindings() if comp in seq.locate_bound_objects(b,world)]
        assert len(bounds)==1
        for frame in (354,396,432):
            u.LevelSequenceEditorBlueprintLibrary.set_current_time(frame)
            actual=comp.get_editor_property('simulation_settings').get_editor_property('external_forces').get_editor_property('air_velocity')
            assert max(abs(a-b) for a,b in zip((actual.x,actual.y,actual.z),s.velocity(frame/24)))<.02,(frame,actual,s.velocity(frame/24))
        u.LevelSequenceEditorBlueprintLibrary.close_level_sequence()
        print('CLOUD PLAYBACK VERIFIED',name)
