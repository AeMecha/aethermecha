"""A native shot assembly. The approved concert and the two tunnel excerpts
remain independent editable sequences, with their original source timecodes."""
from pathlib import Path
import runpy,sys,unreal as u
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[1]/'SensualPrime/Authoring'))
from spyder_intercut import WINDOWS,HUNT_INSERT,HUNT_FRAMES
B='/Game/AetherMecha/Cinematics/RefluxCity/SpyderTunnel'
club='/Game/AetherMecha/Cinematics/RefluxCity/SensualPrime'
E=u.EditorAssetLibrary;tools=u.AssetToolsHelpers.get_asset_tools()
a=u.AssetImportTask();a.filename=str(here.parent/'Source/Ruby_Through_Concrete.wav');a.destination_path=B+'/Audio';a.destination_name='SW_Ruby_Through_Concrete';a.replace_existing=True;a.automated=True;a.save=True;tools.import_asset_tasks([a])
scope=runpy.run_path(str(here/'stage_sump.py'),init_globals={'ON_SET':True})
seq=scope['seq'];A=scope['A'];L=scope['L']
base=E.load_asset(club+'/Edit/LS_SensualPrime');end=base.get_playback_end()+HUNT_FRAMES
path=club+'/Edit/LS_SensualPrime_WithSpyder';master=E.load_asset(path) if E.does_asset_exist(path) else tools.create_asset('LS_SensualPrime_WithSpyder',club+'/Edit',u.LevelSequence,u.LevelSequenceFactoryNew())
master.set_display_rate(u.FrameRate(24,1));master.set_playback_start(0);master.set_playback_end(end);master.set_work_range_start(0);master.set_work_range_end(end/24)
for t in list(master.get_tracks()):master.remove_track(t)
for b in list(master.get_bindings()):b.remove()
master.delete_marked_frames()
shots=master.add_track(u.MovieSceneCinematicShotTrack)
def sub(asset,start,end,source,name):
    t=shots.add_section();t.set_sequence(asset);t.set_range(start,end)
    tick=asset.get_tick_resolution();p=t.parameters;p.start_frame_offset=u.FrameNumber(round(source*tick.numerator/(tick.denominator*24)));t.parameters=p;t.set_shot_display_name(name)
    return t
prior=0
for j,(s,e,o) in enumerate(WINDOWS):
    sub(base,prior,s,prior,'The Ruby | concert')
    sub(seq,s,e+(HUNT_FRAMES if e==HUNT_INSERT else 0),o,('Underworks | a wake in the sump','Underworks | the colony and the Crimstalker')[j]);prior=e
    mark=u.MovieSceneMarkedFrame();mark.frame_number=u.FrameNumber(s);mark.label='Spyder | '+('first sighting' if j==0 else 'the search');master.add_marked_frame(mark)
sub(base,prior+HUNT_FRAMES,end,prior,'The Ruby | return to Unit 04')
def switch(binding,prop,initial):
    tr=binding.add_track(u.MovieSceneBoolTrack);tr.set_property_name_and_path(prop,prop);sec=tr.add_section();sec.set_range(0,end)
    ch=sec.get_all_channels()[0];ch.set_default(initial);ch.add_key(u.FrameNumber(0),initial)
    for s,e,_ in WINDOWS:
        ch.add_key(u.FrameNumber(s),not initial);ch.add_key(u.FrameNumber(e+(HUNT_FRAMES if e==HUNT_INSERT else 0)),initial)
for ob in A.get_all_level_actors():
    own=scope['tag'] in map(str,ob.tags)
    if isinstance(ob,u.PostProcessVolume) and (own or (ob.get_editor_property('unbound') and ob.get_editor_property('enabled'))):
        switch(master.add_possessable(ob),'bEnabled',not own)
    if isinstance(ob,u.LevelSequenceActor) and ob.get_actor_label()=='The Ruby | Sensual Prime master':
        ob.set_sequence(master)
assert len(shots.get_sections())==5
assert E.save_loaded_asset(master,False);assert L.save_current_level()
runner=here.parents[1]/'SpyderEscape/Authoring/stage_runner.py'
if runner.is_file() and E.does_asset_exist('/Game/AetherMecha/Cinematics/RefluxCity/SpyderEscape/Edit/LS_Spyder_PumpRun'):
    runpy.run_path(str(runner))['stage'](True)
print('NATIVE SPYDER EDIT COMPLETE')
print('EX47 SUCCESS')

