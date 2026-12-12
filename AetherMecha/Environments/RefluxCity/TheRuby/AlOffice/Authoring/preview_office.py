"""Play the saved level as a player and confirm the shot handoff and return to the pawn."""
import unreal as u, json,time,traceback
from pathlib import Path
S=Path(__file__).resolve().parents[1]/'Source'; path='/Game/AetherMecha/Cinematics/RefluxCity/AlOffice/L_TheRuby_AlOffice'
ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert ed.load_level(path)
u.EditorPythonScripting.set_keep_python_script_alive(True)
state={'player':None,'started':time.monotonic(),'observed':[],'last':-1}
def stop():
    u.unregister_slate_post_tick_callback(state['handle'])
    ed.editor_request_end_play()
    u.EditorPythonScripting.set_keep_python_script_alive(False)
def tick(delta):
    try:
        age=time.monotonic()-state['started']
        if age>80:raise RuntimeError('Preview timed out')
        world=sub.get_game_world()
        if not world:return
        if state['player'] is None:
            for a in u.GameplayStatics.get_all_actors_of_class(world,u.LevelSequenceActor):
                if a.get_sequence() and a.get_sequence().get_name()=='LS_AlOffice':
                    state['player']=a.get_editor_property('sequence_player');u.AudioMixerLibrary.start_recording_output(world,22.);break
            if not state['player']:return
        p=state['player'];frame=p.get_current_time().time.frame_number.value
        ctrl=u.GameplayStatics.get_player_controller(world,0)
        if p.is_playing():
            cam=p.get_active_camera_component()
            if cam and frame//12!=state['last']:
                label=cam.get_owner().get_actor_label();state['observed'].append([frame,label]);state['last']=frame//12
        elif state['observed'] and state['observed'][-1][0]>=450:
            labels={row[1] for row in state['observed']}
            assert len(labels)==2,labels
            data={'observed_frames_and_cameras':state['observed'],'pawn':u.GameplayStatics.get_player_pawn(world,0).get_name(),'view_target_after_cut':ctrl.get_view_target().get_name(),'movement_restored':not ctrl.is_move_input_ignored(),'look_restored':not ctrl.is_look_input_ignored()}
            u.AudioMixerLibrary.stop_recording_output(world,u.AudioRecordingExportType.WAV_FILE,'PlayInEditor','/tmp/aloffice')
            assert data['movement_restored'] and data['look_restored'] and data['pawn']==data['view_target_after_cut'],data
            (S/'office_playthrough.json').write_text(json.dumps(data,indent=2));print('AL_OFFICE_PLAYED',data);stop()
    except Exception:
        u.log_error(traceback.format_exc());stop()
state['handle']=u.register_slate_post_tick_callback(tick)
ed.editor_request_begin_play()
