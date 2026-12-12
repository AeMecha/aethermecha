"""Cast the current Jay in both playable scenes, then assemble the 90-second edit."""
import math,json,bisect
from pathlib import Path
import unreal as u
E=u.EditorAssetLibrary;ed=u.get_editor_subsystem(u.LevelEditorSubsystem);A=u.get_editor_subsystem(u.EditorActorSubsystem);UE=u.get_editor_subsystem(u.UnrealEditorSubsystem)
tools=u.AssetToolsHelpers.get_asset_tools()
city='/Game/AetherMecha/Cinematics/RefluxCity';folder=city+'/FirstShift'
wake=city+'/SixthAlarm';ruby=city+'/TheRuby'
room='/Game/AetherMecha/Environments/RefluxCity/TheRuby/L_RefluxCity_TheRuby'
mastermap=folder+'/L_FirstShift'
def load(path):
 obj=E.load_asset(path);assert obj,path;return obj
def save(asset):assert E.save_loaded_asset(asset,False)
def performance(name):return load(folder+'/Performance/A_FirstShift_'+name)
def actors():return {a.get_actor_label():a for a in A.get_all_level_actors()}
def cast(level,alarm):
 assert ed.load_level(level)
 found=actors()
 roles={'Jay - projector technician':'Repair'}
 if alarm:roles.update({'Jay - sixth alarm':'Berth','Jay - ready for shift':'Stand'})
 for role,name in roles.items():
  m=found[role].skeletal_mesh_component
  m.set_skeletal_mesh_asset(load('/Game/AetherMecha/Characters/Jay/ReferenceEdition/SK_Jay_Reference'))
  m.set_editor_property('override_materials',[])
  m.set_animation_mode(u.AnimationMode.ANIMATION_SINGLE_NODE)
  data=m.get_editor_property('animation_data');data.anim_to_play=performance(name);data.saved_looping=(name=='Repair');data.saved_playing=(name=='Repair');m.set_editor_property('animation_data',data)
  m.set_editor_property('visibility_based_anim_tick_option',u.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
 assert ed.save_current_level()
def replace_performance(seq):
 roles={'Jay - sixth alarm':'Berth','Jay - ready for shift':'Stand','Jay - projector technician':'Speak'}
 for b in seq.get_bindings():
  if str(b.get_name()) in roles:
   for tr in b.get_tracks():
    if isinstance(tr,u.MovieSceneSkeletalAnimationTrack):
     for sec in tr.get_sections():
      par=sec.params;par.animation=performance(roles[str(b.get_name())]);sec.params=par
 save(seq)
def duplicate(src,dst):
 # Rebuilding uses fresh copies of the two source edits to keep bindings and camera cuts together.
 if E.does_asset_exist(dst):return load(dst)
 a=E.duplicate_asset(src,dst);assert a,dst;return a
def strip_sound(seq,also_sub=False):
 for t in list(seq.get_tracks()):
  if isinstance(t,u.MovieSceneAudioTrack) or (also_sub and isinstance(t,u.MovieSceneSubTrack)):seq.remove_track(t)
 for b in seq.get_bindings():
  for t in list(b.get_tracks()):
   if isinstance(t,u.MovieSceneAudioTrack):b.remove_track(t)
def section(tr,start,end):
 s=tr.add_section();s.set_range(start,end);return s
def music(tr,start,end,sound):
 sec=section(tr,start,end);sec.set_sound(sound);return sec
cast(room,False)
for n in ('JayRepair','Phosphor','NightShift','AfterHours'):replace_performance(load(ruby+'/LS_TheRuby_'+n))
cast(wake+'/L_Jay_SixthAlarm',True)
alarm=load(wake+'/LS_Jay_SixthAlarm');replace_performance(alarm)
for tr in alarm.get_tracks():
 if isinstance(tr,u.MovieSceneAudioTrack):
  for sec in tr.get_sections():
   if sec.get_sound() and sec.get_sound().get_name() in ('Wake_ScratchDialogue','SW_Wake_Recorded'):
    sec.set_sound(load(folder+'/Audio/SW_Wake_Recorded'));sec.set_range(96,96+377)
    tr.set_display_name('Jay | recorded alarm take')
save(alarm)
if E.does_asset_exist(mastermap):
 assert ed.load_level(mastermap)
else:
 assert u.EditorLoadingAndSavingUtils.save_map(UE.get_editor_world(),mastermap)
 assert ed.load_level(mastermap)
found=actors()
found['Jay - projector technician'].set_actor_hidden_in_game(False)
for name in ('The Ruby - Jay repairs Unit 04','The Ruby - house soundtrack','Sixth alarm - play the film'):
 a=found[name];p=a.playback_settings;p.auto_play=False;a.set_editor_property('playback_settings',p)
# The master owns the house sequence and the crowd timing in this cinematic map.
conductor=found['House choreography - soundtrack beat grid']
beat_times=list(conductor.get_editor_property('beat_times'));cast_entries=list(conductor.get_editor_property('cast'))
conductor.set_editor_property('house_show',None)
for a in A.get_all_level_actors():
 if 'FirstShiftFilm' in map(str,a.tags):A.destroy_actor(a)
bed=duplicate(wake+'/LS_Jay_SixthAlarm',folder+'/LS_FirstShift_Quarters')
strip_sound(bed,True);replace_performance(bed);save(bed)
club=duplicate(ruby+'/LS_TheRuby_JayRepair',folder+'/LS_FirstShift_Unit04AndFloor')
strip_sound(club);replace_performance(club)
for b in list(club.get_bindings()):
 parent=b.get_parent()
 if parent.is_valid() and str(parent.get_name()).startswith('First shift |'):b.remove()
for b in list(club.get_bindings()):
 if str(b.get_name()).startswith('First shift |'):b.remove()
cuts=next(t for t in club.get_tracks() if isinstance(t,u.MovieSceneCameraCutTrack))
for sec in list(cuts.get_sections()):
 if sec.get_start_frame()>=444:cuts.remove_section(sec)
def near_beat(sec):return min(beat_times,key=lambda s:abs(s-sec))
# Each camera's placement is in the hall, with enough clearance for the dancing cast.
edit=[
 ('Service clears',50.3,(2715,253,205),(2754,295,219),(2995,616,271),(2995,616,281),34),
 ('Through the crowd',54.4,(3070,20,122),(3438,95,148),(3510,255,138),(3900,210,144),34),
 ('Rue in blue',59.1,(4440,-427,280),(4530,-380,294),(4825,-616,301),(4825,-616,303),50),
 ('Dance partners',63.5,(3935,-432,134),(3970,-351,144),(3763,-290,130),(3768,-290,137),43),
 ('At the decks',68.3,(5198,-175,329),(5230,-130,338),(5610,-40,331),(5610,-40,332),49),
 ('On the white beat',72.4,(4425,22,300),(4170,12,228),(3800,200,127),(3515,145,147),35),
 ('The far projection',77.2,(4250,205,246),(4380,180,257),(4825,616,219),(4825,616,226),35),
 ('Last look from the floor',82.2,(3510,-578,198),(3065,-716,445),(4130,28,157),(4420,90,197),31)
]
master_end=2160;clubstart=763;clubend=master_end-clubstart;club.set_playback_end(clubend)
starts=[444]+[round((near_beat(t+24)-24)*24)-clubstart for _,t,*_ in edit[1:]]+[clubend]
assert all(a<b for a,b in zip(starts,starts[1:]))
V=u.Vector
def key(ch,frame,val):ch.add_key(u.FrameNumber(frame),float(val),interpolation=u.MovieSceneKeyInterpolation.LINEAR)
for i,(label,_,ca,cb,ta,tb,lens) in enumerate(edit):
 start,end=starts[i:i+2];a=A.spawn_actor_from_class(u.CineCameraActor,V(*ca));a.set_actor_label('First shift | '+label);a.tags=['FirstShiftFilm'];a.set_folder_path('First Shift/Cameras')
 c=a.get_cine_camera_component();film=c.filmback;film.sensor_width=36;film.sensor_height=20.25;c.filmback=film;c.current_focal_length=lens;c.current_aperture=4.8 if lens>45 else 6.3
 fs=c.focus_settings;fs.focus_method=u.CameraFocusMethod.MANUAL;c.focus_settings=fs
 b=club.add_possessable(a);tr=section(b.add_track(u.MovieScene3DTransformTrack),start,end);ch=tr.get_all_channels()
 for chan in ch[6:]:chan.set_default(1.)
 cut=section(cuts,start,end);cut.set_camera_binding_id(club.get_binding_id(b))
 comp=club.add_possessable(c);comp.set_parent(b);tr=comp.add_track(u.MovieSceneFloatTrack);tr.set_property_name_and_path('ManualFocusDistance','FocusSettings.ManualFocusDistance');focus=section(tr,start,end).get_all_channels()[0]
 prev=None
 for f in sorted(set([*range(start,end,4),end-1])):
  v=(f-start)/(end-start-1);v=v*v*(3-2*v)
  pos=V(*[x+(y-x)*v for x,y in zip(ca,cb)]);aim=V(*[x+(y-x)*v for x,y in zip(ta,tb)])
  rr=u.MathLibrary.find_look_at_rotation(pos,aim);yaw=rr.yaw if prev is None else prev+math.remainder(rr.yaw-prev,360);prev=yaw
  if f==start:a.set_actor_location_and_rotation(pos,rr,False,True)
  for channel,val in zip(ch,[pos.x,pos.y,pos.z,0,rr.pitch,yaw]):key(channel,f,val)
  key(focus,f,(pos-aim).length())
save(club)
name='LS_FirstShift';master=load(folder+'/'+name) if E.does_asset_exist(folder+'/'+name) else tools.create_asset(name,folder,u.LevelSequence,u.LevelSequenceFactoryNew())
for t in list(master.get_tracks()):master.remove_track(t)
for b in list(master.get_bindings()):b.remove()
master.set_display_rate(u.FrameRate(24,1));master.set_playback_start(0);master.set_playback_end(master_end)
def sub(tr,seq,beg,end,source_start,label):
 s=section(tr,beg,end);s.set_sequence(seq);s.set_range(beg,end)
 r=seq.get_tick_resolution();p=s.parameters;p.start_frame_offset=u.FrameNumber(round(source_start*r.numerator/(24*r.denominator)));s.parameters=p
 if hasattr(s,'set_shot_display_name'):s.set_shot_display_name(label)
 return s
edit_track=master.add_track(u.MovieSceneCinematicShotTrack)
sub(edit_track,bed,0,701,0,'The sixth alarm');sub(edit_track,bed,701,clubstart,946,'Bass through the wall');sub(edit_track,club,clubstart,master_end,0,'Unit 04 and the dance floor')
house=duplicate(wake+'/LS_Wake_HouseCues',folder+'/LS_FirstShift_House')
def bind_to_film_map(seq):
 # Possessables copied from the two source maps must resolve in this world.
 # Component bindings stay relative to their parent after its tracks move.
 world=UE.get_editor_world()
 cuts=[c for t in seq.get_tracks() if isinstance(t,u.MovieSceneCameraCutTrack) for c in t.get_sections()]
 targets=actors()
 for old in list(seq.get_bindings()):
  if old.get_parent().is_valid() or seq.locate_bound_objects(old,world):continue
  label=str(old.get_name());actor=targets[label]
  new=seq.add_possessable(actor)
  assert new.binding_id!=old.binding_id,label
  affected=[c for c in cuts if c.get_camera_binding_id().export_text()==seq.get_binding_id(old).export_text()]
  old.move_binding_contents(new)
  for cut in affected:cut.set_camera_binding_id(seq.get_binding_id(new))
  old.remove()
 for binding in seq.get_bindings():
  assert seq.locate_bound_objects(binding,world),(seq.get_name(),binding.get_name())
 save(seq)
for layer in (bed,club,house):bind_to_film_map(layer)
sub(master.add_track(u.MovieSceneSubTrack),house,0,master_end,576,'The Ruby | house lighting')
tail=section(master.add_track(u.MovieSceneFadeTrack),2137,2160).get_all_channels()[0]
key(tail,2137,0.0);key(tail,2159,1.0)
music(master.add_track(u.MovieSceneAudioTrack),0,master_end,load(folder+'/Audio/SW_FirstShift_Mix'))
def beat(t):
 j=min(len(beat_times)-2,max(0,bisect.bisect_right(beat_times,t)-1))
 return j+(t-beat_times[j])/(beat_times[j+1]-beat_times[j])
# Evaluate actual dance clips in Sequencer so scrubbing, MRQ warm-up and playback
# land on the same beat. Eight-beat spans preserve local tempo changes.
marks=[0]+[round((tt-24)*24) for j,tt in enumerate(beat_times) if j%8==0 and 0<round((tt-24)*24)<master_end]+[master_end]
tick=master.get_tick_resolution()
for entry in cast_entries:
 a=entry.get_editor_property('performer');anim=entry.get_editor_property('loop')
 if not a or not anim:continue
 b=master.add_possessable(a);tr=b.add_track(u.MovieSceneSkeletalAnimationTrack)
 for start,stop in zip(marks,marks[1:]):
  s=section(tr,start,stop);par=s.params;par.animation=anim
  first=beat(24+start/24);last=beat(24+stop/24)
  offset=(.5*(first+entry.get_editor_property('beat_offset')))%anim.get_play_length()
  par.first_loop_start_frame_offset=u.FrameNumber(round(offset*tick.numerator/tick.denominator))
  par.play_rate=u.MovieSceneTimeWarpExtensions.make_time_warp(.5*(last-first)*24/(stop-start));s.params=par
play=A.spawn_actor_from_class(u.LevelSequenceActor,V(0,0,0));play.set_actor_label('First Shift | alarm to dance floor');play.tags=['FirstShiftFilm'];play.set_sequence(master);settings=play.playback_settings;settings.auto_play=True;settings.hide_player=True;settings.hide_hud=True;play.set_editor_property('playback_settings',settings)
save(master);assert ed.save_current_level()
for seq in [bed,club]:
 missing=[str(b.get_name()) for b in seq.get_bindings() if not b.get_parent().is_valid() and not seq.locate_bound_objects(b,UE.get_editor_world())]
 print('FIRST_SHIFT_BINDINGS',seq.get_name(),missing)
 assert not missing,missing
print('FIRST_SHIFT_STAGED',len(cast_entries),starts,master_end)
