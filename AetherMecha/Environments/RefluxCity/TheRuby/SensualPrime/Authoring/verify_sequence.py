"""Reopen the edit and validate performances, camera coverage, the power cut and soundtrack."""
from pathlib import Path
import math,json
import unreal as u
src=Path(__file__).resolve().parents[1]/'Source'
tl=json.loads((src/'timeline.json').read_text());off=tl['outage'];peak=tl['climax']
house_edit=json.loads((src/'HouseMotion/edit.json').read_text())
base='/Game/AetherMecha/Cinematics/RefluxCity/SensualPrime'
assets=u.EditorAssetLibrary
assert u.get_editor_subsystem(u.LevelEditorSubsystem).load_level(base+'/L_TheRuby_SensualPrime')
seq=assets.load_asset(base+'/Edit/LS_SensualPrime')
assert seq.get_display_rate().numerator==24 and seq.get_playback_end()==house_edit['end']
actual={a.get_actor_label():a for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()}
active=actual['The Ruby | Sensual Prime master'].get_sequence()
edit_path=base+'/Edit/LS_SensualPrime_WithSpyder'
if assets.does_asset_exist(edit_path):
    import sys
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    from spyder_intercut import WINDOWS
    assert active==assets.load_asset(edit_path)
    under=assets.load_asset('/Game/AetherMecha/Cinematics/RefluxCity/SpyderTunnel/Edit/LS_Spyder_Underworks_OnSet')
    expected_edits=[];prior=0
    for start,stop,offset in WINDOWS:
        expected_edits.extend([(prior,start,seq,prior),(start,stop,under,offset)])
        prior=stop
    expected_edits.append((prior,seq.get_playback_end(),seq,prior))
    [st]=active.find_tracks_by_type(u.MovieSceneCinematicShotTrack)
    excerpts=sorted(st.get_sections(),key=lambda section:section.get_start_frame())
    assert len(excerpts)==len(expected_edits)
    for excerpt,(start,stop,src_seq,offset) in zip(excerpts,expected_edits):
        assert (excerpt.get_start_frame(),excerpt.get_end_frame(),excerpt.get_sequence())==(start,stop,src_seq)
        rate=src_seq.get_tick_resolution()
        assert excerpt.parameters.start_frame_offset.value==round(offset*rate.numerator/(24*rate.denominator))
else:
    assert active==seq
sections=seq.find_tracks_by_type(u.MovieSceneCameraCutTrack)[0].get_sections()
cuts=sorted((s.get_start_frame(),s.get_end_frame()) for s in sections)
expected=json.loads((src/'camera_edit.json').read_text())
assert cuts==[(i,j) for i,j,_ in expected] and all(a[1]==b[0] for a,b in zip(cuts,cuts[1:]))
audio=sorted((s.get_start_frame(),s.get_end_frame(),s.get_sound().get_name()) for tr in seq.find_tracks_by_type(u.MovieSceneAudioTrack) for s in tr.get_sections())
trace=json.loads((src/'JayTrace/cue.json').read_text())
assert (0,72,'SW_PAPickup') in audio
audio_bed=audio.copy();audio=[item for item in audio if item[2]!='SW_PAPickup']
assert len(audio)==5 and audio[-1]==(off,off+house_edit['shutdown_frames'],'SW_RadioShutdown') and audio[0][:2]==(0,tl['song']) and audio[1][0]==tl['speech'] and audio[1][1]<=tl['song'] and audio[2][:2]==(tl['song'],off)
assert audio[3]==(trace['voice_start'],trace['voice_start']+trace['voice_frames'],'SW_Jay_Troubleshoot')
def pairs(channel):
    return {k.get_time().frame_number.value:k.get_value() for k in channel.get_keys()}
fade=pairs(seq.find_tracks_by_type(u.MovieSceneFadeTrack)[0].get_sections()[0].get_all_channels()[0]);assert fade[off-1]==0 and fade[off]==1
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import projection_fault_cues as fault
assert fade=={0:0.,off-1:0.,off:1.,tl['end']:1.}
assert [2548,2664,'paired sway'] in expected
assert all(any(s==name and b==start for b,e,s in expected) for start,name in [(fault.FIRST_LOOK,'projector restart'),(fault.SECOND_LOOK,'losing registration'),(fault.HANDS_CUT,'hand on the bus')])
bindings={str(b.get_display_name()):b for b in seq.get_bindings()}
def vis(label):
    track=bindings[label].find_tracks_by_type(u.MovieSceneVisibilityTrack)[0]
    return pairs(track.get_sections()[0].get_all_channels()[0])
assert vis('Lhaeira | red projector return')=={0:False,peak:True,off:False}
lost=vis('Hologram - Unit 04')
assert lost[peak]==False
registration=bindings['Hologram - Unit 04'].find_tracks_by_type(u.MovieScene3DTransformTrack)[0].get_sections()[0]
lateral=pairs(registration.get_all_channels()[1])
for hit,strength in fault.SLIPS:
 assert not lost[hit+2] and lost[hit+4] and abs(lateral[hit]-lateral[hit-1])>10 and abs(lateral[hit+8]-lateral[hit-1])<.01
chuck=actual['Chuck | owner on the microphone'];dj=actual['DJ - house resident']
mic=actual['Chuck | house microphone'];glasses=actual['Resident | smoked garnet visor']
assert mic.get_attach_parent_actor()==chuck and glasses.get_attach_parent_actor()==dj
assert str(mic.root_component.get_attach_socket_name())=='J_Bip_R_Hand'
assert str(glasses.root_component.get_attach_socket_name())=='Bip01-Head'
mesh_name=chuck.skeletal_mesh_component.skeletal_mesh_asset.get_name()
chuck_path='/HandoffCast/A_Chuck_OnMic_Portrait' if mesh_name=='SK_Chuck_Handoff' else '/Cast/A_Chuck_OnMic'
cs=assets.load_asset(base+chuck_path);dj_perf=assets.load_asset(base+'/Cast/A_ResidentMix')
def bone(anim,t,name,reference=False):
    p=u.AnimPoseExtensions.get_anim_pose_at_time(anim,t,u.AnimPoseEvaluationOptions())
    fn=u.AnimPoseExtensions.get_ref_bone_pose if reference else u.AnimPoseExtensions.get_bone_pose
    return fn(p,name,u.AnimPoseSpaces.WORLD)
def displaced(parent,child,p):
    return parent.transform_location(child.transform_location(u.Vector(*p)))
fit=[]
for t in (7.,9.,12.,19.,31.,38.,45.,52.,59.):
    hand=bone(cs,t,'J_Bip_R_Hand');head=bone(cs,t,'J_Bip_C_Head')
    lips=head.transform_location(bone(cs,t,'J_Bip_C_Head',True).inverse_transform_location(u.Vector(0,11,154.4)))
    capsule=displaced(hand,mic.root_component.get_relative_transform(),(0,0,8.8))
    fit.append(round((capsule-lips).length(),1));assert 145<head.translation.z<172
assert all(2<d<20 for d in fit),fit
gfit=[]
for t in (0.,2.3,5.1,8.72,11.5):
    h=bone(dj_perf,t,'Bip01-Head');eyes=(bone(dj_perf,t,'Bip01-LEye').translation+bone(dj_perf,t,'Bip01-REye').translation)*.5
    gfit.append(round((displaced(h,glasses.root_component.get_relative_transform(),(0,0,0))-eyes).length(),2))
assert max(gfit)-min(gfit)<.35 and all(1.5<d<5. for d in gfit),gfit
dance=bindings['DJ - house resident'].find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack)[0].get_sections()
assert any(s.params.animation.get_name()=='A_ResidentDance' and s.get_start_frame()==tl['song'] for s in dance)
assert 'Lhaeira | beyond the fire' in bindings and sum(name in ('fireveil','firewide','embers','fireeyes','firecrane') for _,_,name in expected)==5
eyesanim=assets.load_asset(base+'/Cast/A_JayRecognition')
for sec in (0,.3,.72,1.7,4.7,7.8):
 pose=u.AnimPoseExtensions.get_anim_pose_at_time(eyesanim,sec,u.AnimPoseEvaluationOptions())
 for name in ('J_Adj_L_FaceEye','J_Adj_R_FaceEye'):
  q=u.AnimPoseExtensions.get_bone_pose(pose,name,u.AnimPoseSpaces.LOCAL).rotation
  ref=u.AnimPoseExtensions.get_ref_bone_pose(pose,name,u.AnimPoseSpaces.LOCAL).rotation
  assert abs(sum(a*b for a,b in zip(q.to_tuple(),ref.to_tuple())))>.99999
morphs=chuck.skeletal_mesh_component.skeletal_mesh_asset.get_all_morph_target_names()
curves={}
for suffix in ['MTH_A','MTH_E','MTH_I','MTH_O','MTH_U','EYE_Close','MTH_Fun','BRW_Surprised']:
    n=next(n for n in morphs if str(n).endswith(suffix))
    times,values=u.AnimationLibrary.get_float_keys(cs,n);assert len(times)>4 and max(values)>.09
    curves[suffix]=len(times)
    if suffix=='MTH_A':
        source=assets.load_asset(base+'/Cast/A_Chuck_OnMic')
        raw_t,raw_v=u.AnimationLibrary.get_float_keys(source,n)
        # Each recorded exhalation still opens and releases on its mark. The
        # portrait performance deliberately uses a smaller jaw excursion.
        for mark in (18.78,19.06,19.34,19.58,19.88,20.18,20.49):
            reference=max(v for t,v in zip(raw_t,raw_v) if abs(t-mark)<.045)
            vowel_peak=max(v for t,v in zip(times,values) if abs(t-mark)<.045)
            release=min(v for t,v in zip(times,values) if mark+.065<=t<=mark+.115)
            assert reference>.50 and .70*reference<vowel_peak<=reference+.025 and release<.75*vowel_peak,(mark,vowel_peak,release)
# The hair follows the actual body take, including the projection's mid-take
# entrance. Sequencer can return sections in a different order after saving.
if mesh_name=='SK_Chuck_Handoff':
    for part in ('Pepper','Silver'):
        label='Chuck | swept '+part.lower()
        assert vis(label)==vis(chuck.get_actor_label())
        actor=actual[label]
        component=actor.get_component_by_class(u.GroomComponent)
        assert actor.get_attach_parent_actor()==chuck and str(actor.get_attach_parent_socket_name())=='J_Bip_C_Head'
        assert component.groom_asset.get_name()=='GR_Chuck_MicCrop'+part
        assert component.get_material(0).get_name()=='M_Chuck_'+part+'Strands'
        tracks=[t for child in bindings[label].get_child_possessables() for t in child.find_tracks_by_type(u.MovieSceneGroomCacheTrack)]
        [section]=tracks[0].get_sections()
        assert (section.get_start_frame(),section.get_end_frame())==(0,seq.get_playback_end())
        assert section.get_editor_property('params').get_editor_property('groom_cache').get_name()=='Chuck_'+part+'MicBreeze_strands_cache'
    for role,performer in [('fire','Lhaeira | beyond the fire'),('return','Lhaeira | red projector return')]:
        assert actual[performer].skeletal_mesh_component.skeletal_mesh_asset.get_name()=='SK_Lhaeira_Dance'
        body=bindings[performer].find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack)[0]
        motion=sorted((s.get_start_frame(),s.get_end_frame(),s.params.first_loop_start_frame_offset.value,
                       round(u.MovieSceneTimeWarpExtensions.to_fixed_play_rate(s.params.play_rate),5))
                      for s in body.get_sections() if s.params.animation.get_name()=='A_FireDance')
        for layer,cache in [('mantle','Lhaeira_RubyMantleFlow'),('fringe','Lhaeira_RubyWispFlow')]:
            parent=bindings['Lhaeira | '+role+' '+layer]
            [track]=[t for child in parent.get_child_possessables() for t in child.find_tracks_by_type(u.MovieSceneGroomCacheTrack)]
            hair=[]
            for section in track.get_sections():
                params=section.get_editor_property('params')
                assert params.get_editor_property('groom_cache').get_name()==cache+'_strands_cache'
                hair.append((section.get_start_frame(),section.get_end_frame(),params.get_editor_property('first_loop_start_frame_offset').value,
                             round(params.get_editor_property('play_rate'),5)))
            assert sorted(hair)==motion,(role,layer)
# Recompute the facing and reach envelope on the production level rather than trusting labels.
partnerships=json.loads((src/'couples.json').read_text());assert len(partnerships)==78
fire_cast=json.loads((src/'HouseMotion/cast_fire_dance.json').read_text())
kick_cues=json.loads((src/'hologram_kick_cues.json').read_text())
assert kick_cues
cue_cast={entry[0] for entry in kick_cues}
mf=ff=0;clearance=[]
for couple in partnerships:
 p,q=couple;mf+=int(any(v['rig']=='House' for v in couple));ff+=int(all(v['rig']!='House' for v in couple))
 for actor,other in [(p,q),(q,p)]:
  a=actual[actor['actor']];dest=actual[other['actor']].get_actor_location()-a.get_actor_location()
  face=a.get_actor_transform().rotation.rotate_vector(u.Vector(0.,1. if actor['rig']=='House' else -1.,0.))
  assert u.MathLibrary.dot_vector_vector(face,dest.normal())>.998
  track=bindings[actor['actor']].find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack)[0]
  assert {section.params.animation.get_name() for section in track.get_sections()}==({actor['clip'],actor['kick_clip']} if actor['actor'] in cue_cast else {actor['clip']})
  assert all(s.params.animation.get_editor_property('skeleton')==a.skeletal_mesh_component.skeletal_mesh_asset.skeleton for s in track.get_sections())
 clearance.append(dest.length()-p['reach_cm']-q['reach_cm'])
assert (mf,ff)==(68,10) and min(clearance)>10.,(mf,ff,min(clearance))
chtracks=bindings['Chuck | owner on the microphone'].find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack)[0].get_sections()
takes=sorted((s.get_start_frame(),s.params.animation.get_name()) for s in chtracks)
assert takes==[(0,cs.get_name())],takes
words=json.loads((src/'word_times.json').read_text())
title=tl['speech']+round(next(w[1] for w in words if w[0]=='SENSUAL')*24)
out=tl['speech']+math.ceil(words[-1][2]*24)
assert vis(chuck.get_actor_label())=={0:True,out:False}
portraits={'house speaker','host','close','sidehost','laugh','mic portrait','title portrait','final words'}
assert all(n in portraits if b<out else n not in portraits for b,e,n in expected)
assert not any(n in ('exit','meet','chat','reply','dj','decks','launch') for b,e,n in expected)
assert next(n for b,e,n in expected if b<=tl['song']<e)=='opening duet'
assert next(n for b,e,n in expected if b<=title<e)=='title portrait'
events=json.loads((src/'kick_throws.json').read_text())
assert events==[]
fog=actual['The Ruby - drifting haze and visible light shafts']
assert fog.static_mesh_component.get_material(0).get_name()=='M_PrimeFloorBanks'
locks=json.loads((src/'ApprovedFire'/'shots.json').read_text())
assert all([v['start'],v['end'],v['shot']] in expected for v in locks)
for l in 'ABC':
 m=actual['House image screen '+l].static_mesh_component.get_material(2)
 assert m.get_editor_property('parent').get_name()=='M_PrimeScanlines'
 assert m.get_name()=='MI_SensualPrime_'+l and len({u.MaterialEditingLibrary.get_material_instance_texture_parameter_value(m,p).get_name() for p in ('Encounter','Excavator','Sanguine')})>=2
pres=assets.load_asset(base+'/Edit/MRQ_SensualPrime1080').find_setting_by_class(u.MoviePipelineOutputSetting)
assert pres.output_resolution.x==1920 and pres.output_resolution.y==1080 and pres.output_frame_step==1
markers={x.label:x.frame_number.value for x in seq.get_marked_frames_from_sequence(u.MovieSceneTimeUnit.DISPLAY_RATE)}
assert markers['Lhaeira resolves']==peak and markers['Mains failure | radio collapses']==off and markers['Chuck | recorded PA']==tl['speech']
# Measure the direction of the visible hand from elbow through wrist to the middle knuckle.
def joint_cos(pose,fore,wrist,knuckle):
    positions=[u.AnimPoseExtensions.get_bone_pose(pose,j,u.AnimPoseSpaces.WORLD).translation for j in (fore,wrist,knuckle)]
    a,b,c=positions
    return max(-1.,min(1.,u.MathLibrary.dot_vector_vector((b-a).normal(),(c-b).normal())))
arm_angles={};effectors={}
for name in ('A_Chuck_OnMic','A_BarChuck','A_BarPatron','A_ResidentDance','A_ResidentMix'):
    anim=assets.load_asset(base+'/Cast/'+name)
    for side in ('L','R'):
        js=(['Bip01-'+side+'-'+n for n in ('Forearm','Hand','Finger2')] if name.startswith('A_Resident') else
            ['J_Bip_'+side+'_'+n for n in ('LowerArm','Hand','Middle1')])
        readings=[];heights=[];local_curls=[]
        for frame in range(0,round(anim.get_play_length()*24),8):
            pose=u.AnimPoseExtensions.get_anim_pose_at_time(anim,frame/24,u.AnimPoseEvaluationOptions())
            readings.append(math.degrees(math.acos(joint_cos(pose,*js))))
            heights.append(u.AnimPoseExtensions.get_bone_pose(pose,js[1],u.AnimPoseSpaces.WORLD).translation.z)
            if name.startswith('A_Bar'):
                local_curls.append(u.AnimPoseExtensions.get_bone_pose(pose,'J_Bip_'+side+'_Ring2',u.AnimPoseSpaces.LOCAL).rotation.to_tuple())
        arm_angles[name+'_'+side]=round(max(readings),2)
        if local_curls:
            dot=min(abs(sum(a*b for a,b in zip(q,local_curls[0]))) for q in local_curls)
            effectors[name+'_'+side]=[round(max(heights)-min(heights),1),round(math.degrees(2*math.acos(min(1.,dot))),1)]
print('HAND_POSES',arm_angles,effectors)
assert max(arm_angles.values())<34,arm_angles
assert min(v[0] for v in effectors.values())>9 and min(v[1] for v in effectors.values())>3,effectors

# Full-rate sampling catches an elbow snap between two smooth-looking gesture poses.
elbow_steps={}
for name in ('A_BarChuck','A_BarPatron'):
    anim=assets.load_asset(base+'/Cast/'+name)
    for side in ('L','R'):
        prev=None;maximum=0
        for frame in range(round(anim.get_play_length()*24)+1):
            pose=u.AnimPoseExtensions.get_anim_pose_at_time(anim,frame/24,u.AnimPoseEvaluationOptions())
            q=u.AnimPoseExtensions.get_bone_pose(pose,'J_Bip_'+side+'_LowerArm',u.AnimPoseSpaces.LOCAL).rotation.to_tuple()
            if prev:
                d=min(1.,abs(sum(x*y for x,y in zip(prev,q))))
                maximum=max(maximum,math.degrees(2*math.acos(d)))
            prev=q
        elbow_steps[name+'_'+side]=round(maximum,2)
assert max(elbow_steps.values())<6.,elbow_steps

source_move=assets.load_asset('/Game/AetherMecha/Characters/TheRuby/AnimeCast/VRoid/Sample4/Dances/A_f_dancing_affective1')
target_move=assets.load_asset(base+'/Cast/A_FireDance')
heading=u.Rotator(yaw=180).quaternion()
def inverse(q):return u.Quat(-q.x,-q.y,-q.z,q.w)
max_deviation=0
for t in (.125,1.25,2.75,4.5,6.375,7.75):
    for j in ('J_Bip_C_Hips','J_Bip_C_Chest','J_Bip_L_UpperArm','J_Bip_R_UpperArm','J_Bip_L_LowerArm','J_Bip_R_LowerArm','J_Bip_L_Hand','J_Bip_R_Hand'):
        def delta(anim):
            return bone(anim,t,j).rotation*inverse(bone(anim,t,j,True).rotation)
        a=heading*delta(source_move)*inverse(heading);b=delta(target_move)
        d=abs(sum(x*y for x,y in zip(a.to_tuple(),b.to_tuple())))
        max_deviation=max(max_deviation,math.degrees(2*math.acos(min(1.,d))))
print('HOLOGRAM_TRANSFER_ANGLE',max_deviation)
assert max_deviation<2.,max_deviation

report={'spoken_title_frame':title,'featured_kick_dancers':len(cue_cast),'kick_gestures':len(events),'bar_elbow_deg_per_frame':elbow_steps,'wrist_bend_deg':arm_angles,'bar_wrist_travel_cm_and_finger_rotation_deg':effectors,'hologram_rotation_error_deg':round(max_deviation,2),'male_female_pairs':mf,'female_female_pairs':ff,'minimum_partner_clearance_cm':round(min(clearance),1),'forest_fire_angles':5,'editorial_markers':len(markers),'duration_seconds':house_edit['end']/24,'shots':len(cuts),'audio_sections':audio_bed,'native_sequencer_bindings':len(seq.get_bindings()),'kick_cues':len(tl['kicks']),'beat_cues':len(tl['beats']),'mic_grille_to_lips_cm_samples':fit,'goggles_to_eye_center_cm_samples':gfit,'facial_curve_keys':curves,'reveal_frame':peak,'outage_frame':off}
repair_track=bindings['Jay - projector technician'].find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack)[0]
jay_clip=next(section.params.animation for section in repair_track.get_sections() if section.get_start_frame()==trace['scene'][0] and section.get_end_frame()==trace['scene'][1])
assert jay_clip.get_name()=='A_Jay_PacketTrace'
shape_names=[n for n in actual['Jay - projector technician'].skeletal_mesh_component.skeletal_mesh_asset.get_all_morph_target_names()]
morph_count={}
for suffix in ('A','E','I','O','U','Close'):
 name=next(n for n in shape_names if str(n).endswith('Fcl_MTH_'+suffix))
 ts,vs=u.AnimationLibrary.get_float_keys(jay_clip,name);assert len(ts)>20 and max(vs)>.12
 morph_count[suffix]=len(ts)
display=actual['Unit 04 | live packet monitor']
assert display.static_mesh_component.get_material(display.static_mesh_component.get_material_index('Screen')).get_name()=='M_Unit04_PacketGlass'
assert all(n in [v[2] for v in expected] for n in ('service desk','signal fault','follow the bus','packet detail','outside the network'))
native_music=next(t for t in seq.find_tracks_by_type(u.MovieSceneAudioTrack) if str(t.get_display_name())=='Sensual Prime')
gain_keys=pairs(native_music.get_sections()[0].get_all_channels()[0])
assert all(abs(gain_keys[f]-g)<.0001 for f,g in trace['duck_keys'])
report['jay_trace_voice_frames']=trace['voice_frames']
report['jay_trace_mouth_keys']=morph_count
exec(compile((Path(__file__).parent/'verify_floor_performance.py').read_text(),'verify_floor_performance.py','exec'))
(src/'Sequence_validation.json').write_text(json.dumps(report,indent=2)+'\n')
print('NATIVE_VERIFIED',report)
