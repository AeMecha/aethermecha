"""Check the saved scene, editorial timing, native speaker performances and audio cues."""
from pathlib import Path
import json,sys,unreal as u
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root.parent/'Authoring'))
from assets import B,load
P=B+'/BeneathTheNeon'
ed=u.get_editor_subsystem(u.LevelEditorSubsystem);assert ed.load_level(P+'/L_BeneathTheNeon')
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
seq=load(P+'/LS_BeneathTheNeon')
actors=u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()
player=next(a for a in actors if a.get_actor_label()=='Beneath the Neon / Play in Editor')
assert player.get_sequence()==seq and player.playback_settings.auto_play
camera=seq.find_tracks_by_type(u.MovieSceneCameraCutTrack)[0];shots=sorted(camera.get_sections(),key=lambda s:s.get_start_frame())
assert len(shots)==44 and shots[0].get_start_frame()==0 and shots[-1].get_end_frame()==5520
for a,b in zip(shots,shots[1:]):assert a.get_end_frame()==b.get_start_frame()
assert sorted(x.frame_number.value for x in seq.get_marked_frames())==[s.get_start_frame() for s in shots]
bindings=list(seq.get_bindings())
for s in shots:
 b=seq.resolve_binding_id(s.get_camera_binding_id())
 assert len([o for o in seq.locate_bound_objects(b,world) if isinstance(o,u.CineCameraActor)])==1,b.get_display_name()
missing=[str(b.get_display_name()) for b in bindings if not seq.locate_bound_objects(b,world)]
assert not missing,missing
takes={}
for tr in seq.find_tracks_by_type(u.MovieSceneAudioTrack):
 s=tr.get_sections()[0];w=s.get_sound();takes[str(w.get_name())]=[s.get_start_frame(),s.get_end_frame(),float(w.duration)]
assert takes['SW_Conversation'][0]==36 and abs(takes['SW_Conversation'][2]-54.96)<.05,takes
assert takes['SW_X999'][:2]==[0,5520] and takes['SW_TransitAir'][:2]==[0,5520]
clips={p:load(P+'/A_'+p+'Conversation') for p in ('Jay','Ryder')}
def vowels(clip,t):
 model=load('/Game/AetherMecha/Cinematics/RefluxCity/SensualPrime/HandoffCast/SK_Jay_FlightBomber' if 'Jay' in clip.get_name() else '/Game/AetherMecha/Characters/Ryder/SK_Ryder')
 curves=[u.AnimationLibrary.get_float_keys(clip,n) for n in model.get_all_morph_target_names() if any(str(n).endswith('Fcl_MTH_'+k) for k in 'AIUEO')]
 assert len(curves)==5
 return max(float(weights[min(range(len(times)),key=lambda i:abs(times[i]-t))]) for times,weights in curves)
checks={}
for sec,actor in [(34.33,'Jay'),(38.3,'Ryder'),(44.91,'Jay'),(50.12,'Ryder'),(55.55,'Jay')]:
 v={p:vowels(c,sec) for p,c in clips.items()}
 assert v[actor]>.008 and v['Ryder' if actor=='Jay' else 'Jay']<.018,(sec,actor,v)
 checks[str(sec)]=v
result=dict(shots=len(shots),frames=seq.get_playback_end(),bindings=len(bindings),actors=len(actors),audio=takes,speaker_spots=checks)
(root/'Source/validation.json').write_text(json.dumps(result,indent=2))
print('NATIVE REVIEW PASSED',result)
