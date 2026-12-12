"""Sample the authored edit in Sequencer, including the two fades and independently driven eyelids."""
song=tl['song']
assert all(any(b<cue and e>cue+span for b,e,n in expected) for cue,span in [(160,106),(title,148),(song,96)])
assert {'balcony sweep','overhead drift','hall traverse','floor crane'}<={n for _,_,n in expected}
assert [6997,7064,'jayeyes'] in expected
opening=next(row for row in expected if row[2]=='opening duet')
assert opening[0]<song and opening[1]>=tl['beats'][16]
assert {'opening reply','sway reply'}<={name for _,_,name in expected}
assert min(t[1]-t[0] for t in expected if t[2] in ('opening reply','sway reply'))>=4*24
# Check the floor and the edit as saved in Unreal, including the dance active mid-song.
from collections import Counter
locations=[]
headings=set()
styles=Counter()
for group_index, group in enumerate(partnerships):
 assert len({dancer['style'] for dancer in group})==1
 styles[group[0]['style']]+=1
 first,second=[actual[d['actor']].get_actor_location() for d in group]
 headings.add(int((math.degrees(math.atan2(second.y-first.y,second.x-first.x))%180)//15))
 for dancer in group:
  label=dancer['actor']
  pos=actual[label].get_actor_location()
  locations.append((group_index,label,pos.x,pos.y,dancer['radius']))
  track=bindings[label].find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack)[0]
  active=[s.params.animation.get_name() for s in track.get_sections() if s.get_start_frame()<=3600<s.get_end_frame()]
  allowed={dancer['clip']}
  if dancer['accent']:allowed.add(dancer['kick_clip'])
  assert len(active)==1 and active[0] in allowed,(label,active,allowed)
assert len({label for _,label,_,_,_ in locations})==156 and len(headings)>=8
assert set(styles)=={'FigureEight','BodyWave','ArmVeil','SideRock','CallResponse'} and min(styles.values())>=12
neighbour_gap=min(math.hypot(x-u0,y-v)-radius-other for i,(g,_,x,y,radius) in enumerate(locations)
                  for h,_,u0,v,other in locations[:i] if h!=g)
assert neighbour_gap>7.,neighbour_gap
sweeps={}
for shot_number,(b,e,name) in enumerate(expected,1):
 if name not in ('balcony sweep','hall traverse','floor crane','overhead drift'):continue
 label='%02d | %s'%(shot_number,name)
 camera=actual[label].get_cine_camera_component()
 rails=bindings[label].find_tracks_by_type(u.MovieScene3DTransformTrack)[0].get_sections()[0].get_all_channels()
 endpoints=[[key.get_value() for key in channel.get_keys()] for channel in rails[:3]]
 travel=math.dist([axis[0] for axis in endpoints],[axis[-1] for axis in endpoints])
 assert camera.current_focal_length<=24 and travel>350 and e-b>=24*12,(label,travel)
 sweeps[name]={'start_seconds':round(b/24,2),'duration_seconds':round((e-b)/24,2),'travel_cm':round(travel,1),'focal_length_mm':camera.current_focal_length}
report.update({'floor_dancers':len(locations),'pairs_by_dance':dict(Counter(g[0]['unit'] for g in partnerships)),'partner_axis_15_degree_bins':len(headings),
               'minimum_between_pair_clearance_cm':round(neighbour_gap,2),'full_room_shots':sweeps})
# Compare the actual animated segment directions, accommodating the different bind poses.
reference=assets.load_asset(base+'/Cast/A_FireDance')
extensions=u.AnimPoseExtensions
def direction(pose,a,b):
 def xyz(n):return extensions.get_bone_pose(pose,n,u.AnimPoseSpaces.WORLD).translation
 return (xyz(b)-xyz(a)).normal()
evaluations=[extensions.get_anim_pose_at_time(reference,f/24.,u.AnimPoseEvaluationOptions()) for f in range(193)]
errors={}
for rig,spec in fire_cast.items():
 take=assets.load_asset(base+'/Cast/'+spec['clip'])
 assert abs(take.get_play_length()-reference.get_play_length())<.00001
 error=0.;house=rig=='House';turn=-1. if not house else 1.
 for f,original_pose in enumerate(evaluations):
  transferred=extensions.get_anim_pose_at_time(take,f/24.,u.AnimPoseEvaluationOptions())
  for side in 'LR':
   chain=[('UpperArm','LowerArm','UpperArm','Forearm'),('LowerArm','Hand','Forearm','Hand'),('Hand','Middle1','Hand','Finger2'),('UpperLeg','LowerLeg','Thigh','Calf'),('LowerLeg','Foot','Calf','Foot')]
   for start,stop,p0,p1 in chain:
    a='J_Bip_'+side+'_'+start;b='J_Bip_'+side+'_'+stop
    original=direction(original_pose,a,b)
    dest=direction(transferred,'Bip01-'+side+'-'+p0,'Bip01-'+side+'-'+p1) if house else direction(transferred,a,b)
    dot=(original.x*dest.x+original.y*dest.y)*turn+original.z*dest.z
    error=max(error,math.degrees(math.acos(max(-1.,min(1.,dot)))))
 assert error<1.6,(rig,error)
 errors[rig]=round(error,4)
forest_sections=bindings['Lhaeira | beyond the fire'].find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack)[0].get_sections()
def timing(sec):
 p=sec.params
 return (sec.get_start_frame(),sec.get_end_frame(),round(u.MovieSceneTimeWarpExtensions.to_fixed_play_rate(p.play_rate),6),p.first_loop_start_frame_offset.value)
reference_timing=sorted(map(timing,forest_sections))
for j in (14,42):
 for d in partnerships[j]:
  cast_sections=bindings[d['actor']].find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack)[0].get_sections()
  assert sorted(timing(sec) for sec in cast_sections if sec.get_start_frame()>=song)==reference_timing
inventory=json.loads((src/'HouseMotion/hologram_inventory.json').read_text())
variants=json.loads((src/'HouseMotion/projection_cast.json').read_text())
sweep_errors={}
for unit in ('01','02','04'):
 origin=assets.load_asset(inventory['Hologram - Unit '+unit]['asset'])
 sweep_errors[unit]={}
 source_poses=[extensions.get_anim_pose_at_time(origin,f/24.,u.AnimPoseEvaluationOptions()) for f in range(0,193,4)]
 for rig,spec in variants[unit].items():
  take=assets.load_asset(base+'/Cast/'+spec['clip'])
  error=0.;house=rig=='House';turn=-1. if house else 1.
  assert take.get_play_length()==origin.get_play_length()
  for f,original_pose in zip(range(0,193,4),source_poses):
   dest_pose=extensions.get_anim_pose_at_time(take,f/24.,u.AnimPoseEvaluationOptions())
   for side in 'LR':
    for start,stop,p0,p1 in chain:
     a='J_Bip_'+side+'_'+start;b='J_Bip_'+side+'_'+stop
     v=direction(original_pose,a,b)
     w=direction(dest_pose,'Bip01-'+side+'-'+p0,'Bip01-'+side+'-'+p1) if house else direction(dest_pose,a,b)
     dot=(v.x*w.x+v.y*w.y)*turn+v.z*w.z
     error=max(error,math.degrees(math.acos(max(-1.,min(1.,dot)))))
  assert error<1.6,(unit,rig,error)
  sweep_errors[unit][rig]=round(error,4)
report['projection_direction_errors_degrees']=sweep_errors
hit_strength=dict(tl['kicks'])
by_label={d['actor']:d for group in partnerships for d in group}
for label,b,hit,e in kick_cues:
 sections=bindings[label].find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack)[0].get_sections()
 sections=[sec for sec in sections if sec.get_start_frame() in (b,hit)]
 assert len(sections)==2 and hit_strength[hit]>=.82
 first,last=sorted(sections,key=lambda s:s.get_start_frame())
 assert first.get_end_frame()==hit and last.get_end_frame()==e
 for sec,offset,source_frames in [(first,0,83),(last,83,109)]:
  assert sec.params.animation.get_name()==by_label[label]['kick_clip']
  rate=u.MovieSceneTimeWarpExtensions.to_fixed_play_rate(sec.params.play_rate)
  assert sec.params.first_loop_start_frame_offset.value==offset*1000 and abs((sec.get_end_frame()-sec.get_start_frame())*rate-source_frames)<.001
assert len(cue_cast)==24
report['captured_plants_by_sequence_frame']=dict(Counter(hit for _,_,hit,_ in kick_cues))
report['retargeted_dancers']=sum(map(len,partnerships))
report['source_performance']='A_FireDance'
report['maximum_limb_direction_error_degrees_by_rig']=errors
report['reference_frames_checked_per_rig']=len(evaluations)
largest_jump=0.
for pair in partnerships:
 for dancer in pair:
  sections=bindings[dancer['actor']].find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack)[0].get_sections()
  early=sorted((s for s in sections if s.get_start_frame()<song+90),key=lambda s:s.get_start_frame())
  for a,b in zip(early,early[1:]):
   if b.get_start_frame()==out:continue  # alternate blocking becomes visible on the camera cut
   pa,pb=a.params,b.params;length=pa.animation.get_play_length()
   speed=u.MovieSceneTimeWarpExtensions.to_fixed_play_rate(pa.play_rate)
   end_phase=pa.first_loop_start_frame_offset.value/24000.+(a.get_end_frame()-a.get_start_frame())*speed/24.
   jump=abs(math.remainder(end_phase-pb.first_loop_start_frame_offset.value/24000.,length))
   largest_jump=max(largest_jump,jump)
   assert jump<.0001 and a.get_end_frame()==b.get_start_frame(),(dancer,jump)
cue=actual['Dance floor | independent eyelid performances'];parts=cue.get_editor_property('cast')
assert len(parts)==len({x.get_editor_property('performer') for x in parts})
assert set(a['actor'] for pair in partnerships for a in pair)<={x.get_editor_property('performer').get_actor_label() for x in parts}
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
player,host=u.LevelSequencePlayer.create_level_sequence_player(world,seq,u.MovieSceneSequencePlaybackSettings())
position=u.MovieSceneSequencePlaybackParams();position.position_type=u.MovieScenePositionType.FRAME
def sample(f):
 position.frame=u.FrameTime(u.FrameNumber(f));player.set_playback_position(position)
 assert abs(cue.get_editor_property('performance_seconds')-f/24)<.0001
# Check the actual material instances that Sequencer applies to the five projected surfaces.
hologram=actual['Hologram - Unit 04'].skeletal_mesh_component
for f,value in [(fault.SECOND_LOOK+5,.035),(fault.SLIPS[3][0],1.),(fault.SLIPS[4][0]+9,.035)]:
 sample(f)
 assert all(isinstance(m,u.MaterialInstanceDynamic) and abs(m.get_scalar_parameter_value('Fault enabled')-value)<.015 for m in hologram.get_materials()),(f,value)
report['unit04_timed_signal_slips']=len(fault.SLIPS)
heads=[actual['House truss | '+str(i)].light_component for i in range(1,7)]
sample(song-1)
assert max(h.intensity for h in heads)==0
drop=song+round(72.89*24)
pulse=[]
for f in range(drop,drop+48,2):
 sample(f);pulse.append(sum(h.intensity for h in heads))
assert max(pulse)>5000 and max(pulse)-min(pulse)>2000,pulse
sample(trace['voice_start']+85)
assert max(h.intensity for h in heads)<.1
assert 'House speaker | ribbed 28-inch woofer' in actual
report['first_kick_phrase_light_range']=[round(min(pulse)),round(max(pulse))]
mask=actual['PA | black stage masking'].static_mesh_component
def density(f):
 sample(f);return mask.get_material(0).get_scalar_parameter_value('Density')
for b,e,start,stop in [(160,266,0,1),(1040,1188,1,0)]:
 vals=[density(f) for f in range(b,e+1,2)]
 assert abs(vals[0]-start)<.001 and abs(vals[-1]-stop)<.001
 assert max(abs(q-p) for p,q in zip(vals,vals[1:]))<.04
checked=set()
for part in parts:
 a=part.get_editor_property('performer');comp=a.skeletal_mesh_component
 m=comp.skeletal_mesh_asset
 assert 'RubyBlink' in map(str,m.get_all_morph_target_names())
 if m.get_name() in checked:continue
 checked.add(m.get_name())
 on=part.get_editor_property('onsets')[5];duration=part.get_editor_property('duration')
 sample(round(24*(on+.41*duration)))
 assert comp.get_morph_target('RubyBlink')>.85
 sample(round(24*(on+duration+.08)))
 assert comp.get_morph_target('RubyBlink')<.01
capture_component=actual['Unit 04 | live packet monitor'].static_mesh_component
screen_index=capture_component.get_material_index('Screen')
screen_samples={}
setup_frame=trace['setup'][0]+72
for frame in (setup_frame,trace['voice_start']+218,trace['voice_start']+305,trace['voice_start']+409):
 sample(frame)
 glass=capture_component.get_material(screen_index)
 assert isinstance(glass,u.MaterialInstanceDynamic),(frame,glass.get_name())
 screen_samples[frame]=round(glass.get_scalar_parameter_value('CaptureFrame'),2)
assert 0<screen_samples[setup_frame]<12 and 24<=screen_samples[trace['voice_start']+305]<27 and screen_samples[trace['voice_start']+409]==31.
report['packet_capture_display_frames_sampled']=screen_samples
player.stop()
shape_data=json.loads((src/'blink_shapes.json').read_text())
boots=[name for name,data in shape_data.items() if data.get('boots',{}).get('source_triangles')==15844]
assert len(boots)==5
report.update({'peak_pickup_phase_seam_seconds':round(largest_jump,6),'independent_blink_performers':len(parts),'blink_meshes_sampled':len(checked),'refitted_boot_models':boots,'host_dimmer_frames':106,'spoken_red_reveal_frames':148,'approved_jay_reaction_frame_range':[6997,7064]})
import sys
sys.path.insert(0,'/mnt/MECHA/UnrealCache/AetherMecha/ProjectionPython')
sys.path.insert(0,str(Path(__file__).parent))
from performance_boots import confirm_sole_binding
report['boot_sole_vertices_checked']=sum(confirm_sole_binding(assets.load_asset(base+'/Cast/Eyelids/'+name)) for name in boots)
