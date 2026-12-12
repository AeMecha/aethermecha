from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import cloud_stage as c
u=c.u
assert c.level.load_level(c.B+'/PortraitReview/L_PortraitReview')
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
seq=u.load_asset(c.B+'/PortraitReview/LS_PortraitReview')
actor=next(a for a in c.actors.get_all_level_actors() if a.get_actor_label()=='Jay | cinematic strand groom')
comp=actor.get_component_by_class(u.GroomComponent)
bound=[b for b in seq.get_bindings() if comp in seq.locate_bound_objects(b,world)]
print('BREEZE COMPONENT',[(b.get_name(),len(b.get_tracks())) for b in bound])
assert len(bound)==1
editor=u.LevelSequenceEditorBlueprintLibrary
assert editor.open_level_sequence(seq)
for i in (366,402,438):
    editor.set_current_time(i)
    v=comp.get_editor_property('simulation_settings').get_editor_property('external_forces').get_editor_property('air_velocity')
    print('BREEZE SAMPLE',i,(v.x,v.y,v.z),c.velocity(i/24))
editor.close_level_sequence()
ref=c.E.duplicate_asset(seq.get_path_name().split('.')[0],c.F+'/LS_WindReference') if not c.E.does_asset_exist(c.F+'/LS_WindReference') else u.load_asset(c.F+'/LS_WindReference')
for b in ref.get_bindings():
    if b.get_id()!=bound[0].get_id():continue
    for tr in b.get_tracks():
        if 'AirVelocity' not in str(tr.get_property_path()):continue
        for sec in tr.get_sections():
            for chan in sec.get_all_channels():
                for key in chan.get_keys():chan.remove_key(key)
                chan.set_default(0.)
c.save(ref)
p=c.F+'/MRQ_Calm'
cfg=c.E.duplicate_asset(c.F+'/MRQ_Quick',p) if not c.E.does_asset_exist(p) else u.load_asset(p)
o=cfg.find_setting_by_class(u.MoviePipelineOutputSetting);o.output_directory=u.DirectoryPath(str(c.out/'Calm'));c.save(cfg)
print('BREEZE TEST READY')
