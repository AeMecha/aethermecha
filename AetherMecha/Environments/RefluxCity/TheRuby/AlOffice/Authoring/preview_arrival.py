"""Play the saved level as a player and confirm the shot handoff and return to the pawn."""
import unreal as u, json,time,traceback,math,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from office_picture_edit import edit_frame
S=Path(__file__).resolve().parents[1]/'Source/Arrival'; path='/Game/AetherMecha/Cinematics/RefluxCity/AlOffice/L_TheRuby_ServiceCall'
ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert ed.load_level(path)
u.EditorPythonScripting.set_keep_python_script_alive(True)
edit=json.loads((S/'cues.json').read_text())
state={'optics':{},'player':None,'started':time.monotonic(),'observed':[],'last':-1,'cast':{},'spans':{},'doors':{},'door_samples':[]}
def stop():
    u.unregister_slate_post_tick_callback(state['handle'])
    ed.editor_request_end_play()
    u.EditorPythonScripting.set_keep_python_script_alive(False)
def tick(delta):
    try:
        age=time.monotonic()-state['started']
        if age>155:raise RuntimeError('Preview timed out')
        world=sub.get_game_world()
        if not world:return
        if state['player'] is None:
            for a in u.GameplayStatics.get_all_actors_of_class(world,u.LevelSequenceActor):
                if a.get_sequence() and a.get_sequence().get_name()=='LS_TheRuby_ServiceCall':
                    state['player']=a.get_editor_property('sequence_player');u.AudioMixerLibrary.start_recording_output(world,54.);break
            if not state['player']:return
            for act in u.GameplayStatics.get_all_actors_of_class(world,u.SkeletalMeshActor):
                label=act.get_actor_label()
                if not label.startswith(('Floor dancer','Hologram - Unit','Gallery patron')):continue
                c=act.skeletal_mesh_component
                bone=next(k for k in ('J_Bip_R_Hand','Bip01-R-Hand') if c.get_bone_index(k)>=0)
                state['cast'][label]=(c,bone)
            state['return_lamp']=next(a.light_component for a in u.GameplayStatics.get_all_actors_of_class(world,u.SpotLight) if a.get_actor_label()=='Unit 04 | blue across Jay')
            state['return_samples']=[]
            state['doors']={a.get_actor_label():a for a in u.GameplayStatics.get_all_actors_of_class(world,u.StaticMeshActor) if a.get_actor_label() in ('Lock 3 | port leaf','Lock 3 | starboard leaf')}
        p=state['player'];frame=p.get_current_time().time.frame_number.value
        ctrl=u.GameplayStatics.get_player_controller(world,0)
        if p.is_playing():
            cam=p.get_active_camera_component()
            if edit_frame(1176)<=frame<edit_frame(1220):
                state['return_samples'].append([frame,round(state['return_lamp'].intensity,2)])
            if cam and frame//12!=state['last']:
                label=cam.get_owner().get_actor_label();state['observed'].append([frame,label]);state['last']=frame//12
                if label in edit['rails']:
                    state['optics'].setdefault(label,[]).append([frame,round(cam.current_focal_length,2),cam.get_owner().get_actor_location().to_tuple()])
                state['door_samples'].append([frame,abs(state['doors']['Lock 3 | port leaf'].get_actor_location().y-state['doors']['Lock 3 | starboard leaf'].get_actor_location().y)-159.5])
                if edit_frame(840)<=frame<=edit_frame(1210):
                    for name,(mesh,bone) in state['cast'].items():
                        vec=mesh.get_socket_location(bone).to_tuple()
                        span=state['spans'].setdefault(name,[vec,0.]);span[1]=max(span[1],math.dist(span[0],vec))
        elif state['observed'] and state['observed'][-1][0]>=edit_frame(1220):
            # Check that the dance floor continues playing when the shot releases the pawn.
            sample={name:mesh.get_socket_location(bone).to_tuple() for name,(mesh,bone) in state['cast'].items()}
            if 'after_cut' not in state:
                state['after_cut']=(time.monotonic(),sample);return
            when,previous=state['after_cut']
            if time.monotonic()-when<.67:return
            after={n:math.dist(vec,previous[n]) for n,vec in sample.items()}
            labels={row[1] for row in state['observed']}
            assert labels=={s[0] for s in json.loads((S/'cues.json').read_text())['shots']},labels
            data={'observed_frames_and_cameras':state['observed'],'pawn':u.GameplayStatics.get_player_pawn(world,0).get_name(),'view_target_after_cut':ctrl.get_view_target().get_name(),'movement_restored':not ctrl.is_move_input_ignored(),'look_restored':not ctrl.is_look_input_ignored()}
            data['cast_wrist_range_cm']={n:round(v[1],2) for n,v in state['spans'].items()};data['door_clearance_cm']=state['door_samples'];data['gameplay_moving_performers']=sum(v>.12 for v in after.values())
            assert data['gameplay_moving_performers']>=len(after)*.98,(data['gameplay_moving_performers'],len(after))
            assert len(data['cast_wrist_range_cm'])>=170 and min(data['cast_wrist_range_cm'].values())>1., sorted(data['cast_wrist_range_cm'].items(),key=lambda q:q[1])[:8]
            assert state['door_samples'][0][0]<12 and all(abs(gap-314.5)<.1 for _,gap in state['door_samples'])
            samples=state['return_samples']
            assert any(edit_frame(1176)<=f<edit_frame(1190) and v<.5 for f,v in samples) and any(f>=edit_frame(1198) and v>10 for f,v in samples),samples
            data['projector_return_cd']=samples
            data['camera_travel_and_zoom']={}
            for name,values in state['optics'].items():
                first,last=values[0],values[-1]
                travel=math.dist(first[2],last[2])
                direction=1 if edit['rails'][name][2]>next(shot[3] for shot in edit['shots'] if shot[0]==name) else -1
                assert direction*(last[1]-first[1])>.5 and travel>12,name
                data['camera_travel_and_zoom'][name]=[round(travel,1),first[1],last[1]]
            assert set(data['camera_travel_and_zoom'])==set(edit['rails'])
            u.AudioMixerLibrary.stop_recording_output(world,u.AudioRecordingExportType.WAV_FILE,'ServiceCallPIE','/tmp/aloffice')
            assert data['movement_restored'] and data['look_restored'] and data['pawn']==data['view_target_after_cut'],data
            (S/'played.json').write_text(json.dumps(data,indent=2));print('SERVICE_CALL_PLAYED',data);stop()
    except Exception:
        u.log_error(traceback.format_exc());stop()
state['handle']=u.register_slate_post_tick_callback(tick)
ed.editor_request_begin_play()
