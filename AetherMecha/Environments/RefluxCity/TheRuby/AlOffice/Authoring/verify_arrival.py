"""Reopen the saved scene, verify the camera and PCM boundaries, and sample compressed poses."""
import unreal as u,json,math,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from office_picture_edit import edit_frame, IN_FRAME, OUT_FRAME, sound_name
S=Path(__file__).resolve().parents[1]/'Source/Arrival';cue=json.loads((S/'cues.json').read_text());route=json.loads((S/'route.json').read_text())['rows']
B='/Game/AetherMecha/Cinematics/RefluxCity/AlOffice';ed=u.get_editor_subsystem(u.LevelEditorSubsystem);assert ed.load_level(B+'/L_TheRuby_ServiceCall')
E=u.EditorAssetLibrary;seq=E.load_asset(B+'/Edit/LS_TheRuby_ServiceCall')
A={a.get_actor_label():a for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()}
plays=[a for a in A.values() if isinstance(a,u.LevelSequenceActor) and a.playback_settings.auto_play]
assert len(plays)==1 and plays[0].get_sequence()==seq
cuts=[(sec.get_start_frame(),sec.get_end_frame()) for tr in seq.get_tracks() if isinstance(tr,u.MovieSceneCameraCutTrack) for sec in tr.get_sections()]
assert cuts==[(-18 if i==0 else s[1],s[2]) for i,s in enumerate(cue['shots'])]
seq.set_display_rate(u.FrameRate(48000,1))
tracks={}
for owner,trs in [('master',seq.get_tracks())]+[(str(b.get_display_name()),b.get_tracks()) for b in seq.get_bindings()]:
    for tr in trs:
        if isinstance(tr,u.MovieSceneAudioTrack):
            [s]=tr.get_sections();n=str(tr.get_display_name());assert s.get_sound().get_name()=='SW_'+sound_name(n);tracks[n]=[s.get_start_frame(),s.get_end_frame(),owner]
            if n in ['CheckIn','Al','Yeah','Check']:assert s.get_override_attenuation() and s.get_attenuation_settings().attenuation.spatialize
for n,a,b,_ in cue['tracks']:assert tracks[n][:2]==[a,b]
assert set(tracks)=={'CheckIn','Al','Yeah','Check','RackFans','RubyBeyondDoor'},tracks
assert tracks['CheckIn']==[120000,120000+round(E.load_asset(B+'/Audio/SW_CheckIn').duration*48000),'Jay - projector technician']
assert tracks['CheckIn'][1]<tracks['Al'][0]
assert A['Rack row | overhead extraction fan'].static_mesh_component.cast_shadow
assert A['Intake | moving blade shadow'].light_component.cast_shadows
assert tracks['Yeah'][0]-tracks['Al'][0]==288000 and tracks['Check'][0]==tracks['Al'][1]
seq.set_display_rate(u.FrameRate(24,1))
bindings={str(b.get_display_name()):b for b in seq.get_bindings()}
assert len(cue['dancers'])>=170
house={}
for part in A['House choreography - soundtrack beat grid'].get_editor_property('cast'):
    actor=part.get_editor_property('performer')
    clip=part.get_editor_property('loop')
    if actor and clip:house[actor.get_actor_label()]=clip
pairs=json.loads((Path(__file__).resolve().parents[2]/'SensualPrime/Source/couples.json').read_text())
sources={d['actor']:d['source_actor'] for pair in pairs for d in pair}
restored={}
for n,clip in cue['dancers'].items():
    [track]=bindings[n].find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack)
    sections=sorted(track.get_sections(),key=lambda s:s.get_start_frame())
    house_part=n.startswith(('Floor dancer','Gallery patron','Hologram - Unit'))
    expected=[(0,OUT_FRAME),(OUT_FRAME,edit_frame(780)),(edit_frame(780),edit_frame(1248))] if house_part else [(0,OUT_FRAME),(OUT_FRAME,edit_frame(1248))]
    assert [(s.get_start_frame(),s.get_end_frame()) for s in sections]==expected,n
    assert all(s.params.animation.get_name()==clip for s in sections),n
    playback=A[n].skeletal_mesh_component.get_editor_property('animation_data')
    assert playback.anim_to_play==sections[-1].params.animation and playback.saved_playing and playback.saved_looping and playback.saved_play_rate>0,n
    if house_part:
        original=house[sources.get(n,n)]
        assert playback.anim_to_play==original,n
        restored[n]=original.get_path_name()
# Resolve the footwear on the saved actors, including the two close to the lens.
import sys
prime=Path(__file__).resolve().parents[2]/'SensualPrime'
sys.path.insert(0,'/mnt/MECHA/UnrealCache/AetherMecha/ProjectionPython')
sys.path.insert(0,str(prime/'Authoring'))
from performance_boots import confirm_sole_binding
fits={n for n,details in json.loads((prime/'Source/blink_shapes.json').read_text()).items() if 'boots' in details}
footwear={};boot_models={}
for label in cue['dancers']:
    comp=A[label].skeletal_mesh_component;model=comp.skeletal_mesh_asset
    if model.get_name() not in fits:continue
    assert model.get_path_name().split('.')[0]=='/Game/AetherMecha/Cinematics/RefluxCity/SensualPrime/Cast/Eyelids/'+model.get_name()
    assert comp.forced_lod_model==1,label
    footwear[label]=model.get_name();boot_models[model.get_name()]=model
assert set(boot_models)==fits and all(n in footwear for n in ('Floor dancer 12','Floor dancer 56','Floor dancer 118'))
verified_soles=sum(confirm_sole_binding(model) for model in boot_models.values())
for letter in 'ABC':
    mat=A['House image screen '+letter].static_mesh_component.get_material(2)
    assert mat.get_name()=='MI_SensualPrime_'+letter
    imgs={u.MaterialEditingLibrary.get_material_instance_texture_parameter_value(mat,slot).get_name() for slot in ('Excavator','Encounter','Highland','Sanguine','Feast')}
    assert imgs=={'T_SensualPrime','T_HouseSound','T_RefluxAfterHours'},imgs
for side in ('port','starboard'):
    n='Lock 3 | '+side+' leaf';assert abs(A[n].get_actor_location().y)>230
    assert n not in bindings or not bindings[n].find_tracks_by_type(u.MovieScene3DTransformTrack)
for name,lo,hi,lens,ap,exp,xyz,target,roll in cue['shots']:
    actor=A[name]
    motion=bindings[name].find_tracks_by_type(u.MovieScene3DTransformTrack)
    assert bool(motion)==(name in cue['rails'] or name=='Tofu on the workbench') and actor.get_attach_parent_actor() is None,name
    if motion:
        [section]=motion[0].get_sections();channels=section.get_all_channels()
        assert section.get_start_frame()==lo and section.get_end_frame()==hi
        last=[c.get_keys()[-1].get_value() for c in channels[:3]]
        if name=='Tofu on the workbench':
            assert math.dist(last,xyz)<.01 and channels[4].get_keys()[-1].get_value()-channels[4].get_keys()[0].get_value()>14
        else:assert math.dist(last,cue['rails'][name][0])<.01,name
    assert (actor.get_actor_location()-u.Vector(*xyz)).length()<.01 and abs(actor.get_actor_rotation().roll-roll)<.01,name
# The lens can rack through the doorway, but its position stays on Al's side.
door=bindings['The warm doorway']
[focus]=[t for child in door.get_child_possessables() for t in child.find_tracks_by_type(u.MovieSceneFloatTrack)
         if str(t.get_property_path())=='FocusSettings.ManualFocusDistance']
knots=focus.get_sections()[0].get_all_channels()[0].get_keys()
distance=[k.get_value() for k in knots]
assert len(distance)==72 and distance[0]>2*distance[-1] and min(distance)>55 and max(abs(a-b) for a,b in zip(distance,distance[1:]))<8
# Both sources of spill on the cheek must ramp across a failing projector.
for name in ('Unit 04 | blue across Jay','Unit 04 | image return'):
    [level]=[t for child in bindings[name].get_child_possessables() for t in child.find_tracks_by_type(u.MovieSceneFloatTrack)
             if str(t.get_property_path())=='Intensity']
    keys=sorted((k.get_time().frame_number.value,k.get_value()) for k in level.get_sections()[0].get_all_channels()[0].get_keys())
    assert max(abs(vb-va)/(b-a) for (a,va),(b,vb) in zip(keys,keys[1:]))<.35,name
# The food and Al share one stationary lens, with a single continuous pull.
insert=A['Tofu on the workbench'];component=insert.get_cine_camera_component()
lens_binding=next(b for b in seq.get_bindings() if b.get_parent()==bindings['Tofu on the workbench'] and b.find_tracks_by_type(u.MovieSceneFloatTrack))
[focus_track]=lens_binding.find_tracks_by_type(u.MovieSceneFloatTrack)
assert str(focus_track.get_property_path())=='FocusSettings.ManualFocusDistance'
[focus_section]=focus_track.get_sections()
values=[k.get_value() for k in focus_section.get_all_channels()[0].get_keys()]
assert len(values)==63 and 78<values[0]<90 and 135<values[-1]<160 and all(a<=b for a,b in zip(values,values[1:]))
assert abs(component.current_aperture-1.5)<.01
# The open-door dip is tied to the actor crossing the doorway, in world space.
door_x=A['Lock 3 | port leaf'].get_actor_location().x
crossing=next(f for f in range(780,1100) if route[f][0]>=door_x)
[fade_track]=[tr for tr in seq.get_tracks() if isinstance(tr,u.MovieSceneFadeTrack)]
[fade_section]=fade_track.get_sections()
fade={k.get_time().frame_number.value:k.get_value() for k in fade_section.get_all_channels()[0].get_keys()}
assert [fade[f] for f in (117,OUT_FRAME,edit_frame(271))]==[0,1,0]
assert fade[143]<1 and fade[145]<1
assert seq.get_playback_end()==1152 and len(cuts)==16
assert ('The warm doorway',OUT_FRAME) in [(s[0],s[1]) for s in cue['shots']]
assert 953<=crossing<=955 and fade[edit_frame(953)]==0 and fade[edit_frame(960)]==1 and fade[edit_frame(965)]==0
assert cuts[-7:-3]==[(edit_frame(lo),edit_frame(hi)) for lo,hi in [(780,854),(854,960),(960,1005),(1005,1088)]]
assert all(s[0] not in cue['rails'] for s in cue['shots'] if s[1]<edit_frame(312))
assert route[796][0]>route[784][0]+25
assert all('Bench 02 | '+name+' glass' in A for name in ('Orchid','Ice','Ruby'))
[jay_track]=bindings['Jay - projector technician'].find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack)
jay_parts=sorted(jay_track.get_sections(),key=lambda s:s.get_start_frame())
assert [(p.get_start_frame(),p.get_end_frame(),p.params.start_frame_offset.value) for p in jay_parts]==[(0,OUT_FRAME,0),(OUT_FRAME,1152,IN_FRAME*2000)]
anim=E.load_asset(B+'/Performance/A_Jay_ServiceCall');mesh=A['Jay - projector technician'].skeletal_mesh_component.skeletal_mesh_asset
assert mesh.skeleton==anim.get_editor_property('skeleton')
motion_errors=[];feet=[];bridge=E.load_asset(B+'/Performance/A_Al_Office')
cup=A['Al | white lidded coffee'];assert cup.get_attach_parent_actor()==A['Al | maintenance chief']
rel=cup.root_component.get_editor_property('relative_location');q=cup.root_component.get_editor_property('relative_rotation').quaternion()
upright=[];travel=[];prev=None
for f in range(1248):
    pose=u.AnimPoseExtensions.get_anim_pose_at_time(anim,f/24,u.AnimPoseEvaluationOptions())
    def p(n):return u.AnimPoseExtensions.get_bone_pose(pose,n,u.AnimPoseSpaces.WORLD)
    eye=(p('J_Adj_L_FaceEye').translation+p('J_Adj_R_FaceEye').translation)*.5
    motion_errors.append((eye-u.Vector(*route[f][4:7])).length())
    feet.append(p('J_Bip_L_Foot').translation.x-p('J_Bip_R_Foot').translation.x)
    if 312<=f<312+444:
        pose=u.AnimPoseExtensions.get_anim_pose_at_time(bridge,(f-312)/24,u.AnimPoseEvaluationOptions())
        h=p('J_Bip_R_Hand');pos=h.transform_location(rel);axis=(h.rotation*q).rotate_vector(u.Vector(0,0,1))
        upright.append(math.degrees(math.acos(min(1.,axis.z))));travel.append((pos-prev).length() if prev else 0);prev=pos
assert max(motion_errors)<1.2 and min(feet)>10 and max(upright)<1 and max(travel)<.3,(max(motion_errors),min(feet),max(upright),max(travel))
assert (A['Desk | pig mascot'].get_actor_location()-u.Vector(1579.1,231.9,76.55)).length()<.02
out=dict(restored_house_performers=len(restored),distinct_house_clips=len(set(restored.values())),fitted_boot_performers=len(footwear),verified_sole_vertices=verified_soles,cuts=cuts,tracks=tracks,max_eye_landmark_error_cm=max(motion_errors),minimum_ankle_separation_cm=min(feet),cup_max_tilt_degrees=max(upright),cup_max_travel_cm_per_frame=max(travel),map=ed.get_current_level().get_path_name() if hasattr(ed,'get_current_level') else 'L_TheRuby_ServiceCall')
(S/'native_check.json').write_text(json.dumps(out,indent=2));print('SERVICE_CALL_MEASURED',out)
