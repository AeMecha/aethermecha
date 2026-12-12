"""Reopen the saved cut and sample the imported, compressed performance at every displayed frame."""
import json, math, unreal as u
from pathlib import Path
S=Path(__file__).resolve().parents[1]/'Source';cues=json.loads((S/'cues.json').read_text());land=json.loads((S/'seated_targets.json').read_text())
B='/Game/AetherMecha/Cinematics/RefluxCity/AlOffice';E=u.EditorAssetLibrary;ed=u.get_editor_subsystem(u.LevelEditorSubsystem);assert ed.load_level(B+'/L_TheRuby_AlOffice')
seq=E.load_asset(B+'/Edit/LS_AlOffice');actors={a.get_actor_label():a for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()}
assert seq.get_display_rate().numerator==24 and seq.get_tick_resolution().numerator==48000
players=[a for a in actors.values() if isinstance(a,u.LevelSequenceActor) and a.playback_settings.auto_play]
assert len(players)==1 and players[0].get_sequence()==seq and any(isinstance(a,u.PlayerStart) for a in actors.values())
cuts=[(s.get_start_frame(),s.get_end_frame()) for tr in seq.get_tracks() if isinstance(tr,u.MovieSceneCameraCutTrack) for s in tr.get_sections()]
assert cuts==[(-18,cues['camera_cut']),(cues['camera_cut'],cues['end_frame'])]
# Read in native tick units, preserving the public display rate on disk.
seq.set_display_rate(u.FrameRate(48000,1))
tracks={}
for b in seq.get_bindings():
    for tr in b.get_tracks():
        if isinstance(tr,u.MovieSceneAudioTrack):
            [s]=tr.get_sections();sw=s.get_sound();n=sw.get_name()[3:]
            assert s.get_override_attenuation() and s.get_attenuation_settings().attenuation.spatialize
            tracks[n]=[s.get_start_frame(),s.get_end_frame(),str(b.get_display_name())]
seq.set_display_rate(u.FrameRate(24,1))
for n,start,end,g in cues['tracks']:assert tracks[n][:2]==[start,end],tracks
assert tracks['Check'][0]==round(48000*E.load_asset(B+'/Audio/SW_Al').duration)
anim=E.load_asset(B+'/Performance/A_Al_Office');al=actors['Al | maintenance chief'];cup=actors['Al | white lidded coffee']
assert seq.get_clock_source()==u.UpdateClockSource.AUDIO
costume={str(s.material_slot_name) for s in al.skeletal_mesh_component.skeletal_mesh_asset.materials}
assert {'Al_Acetate','Al_Stubble','Al_ClubShell','Al_RubyMark','Al_Coverall'}<=costume,costume
assert 'Al | BenchClutter' in actors and 'Al | spring pig and balanced marker' in actors
pig=actors['Al | spring pig and balanced marker'].static_mesh_component.static_mesh
mascot=actors['Desk | pig mascot'];heads=actors['Al | spring pig and balanced marker']
assert heads.get_attach_parent_actor()==mascot
assert (mascot.get_actor_location()-u.Vector(1579.1,231.9,76.55)).length()<.02
assert abs(heads.root_component.get_editor_property('relative_location').z-7.7)<.001
bounds=pig.get_bounds();assert bounds.origin.z+bounds.box_extent.z>16 and bounds.box_extent.z>7
assert cup.get_attach_parent_actor()==al and str(cup.root_component.get_attach_socket_name())=='J_Bip_R_Hand'
rel=cup.root_component.get_editor_property('relative_location');r=cup.root_component.get_editor_property('relative_rotation').quaternion()
samples=[];prev=None;feet=[]
for i in range(cues['end_frame']):
    pose=u.AnimPoseExtensions.get_anim_pose_at_time(anim,i/24,u.AnimPoseEvaluationOptions())
    def get(n):return u.AnimPoseExtensions.get_bone_pose(pose,'J_Bip_'+n,u.AnimPoseSpaces.WORLD)
    hand=get('R_Hand');v=hand.transform_location(rel);axis=(hand.rotation*r).rotate_vector(u.Vector(0,0,1))
    tip=[get('R_'+j+'3').translation for j in ('Index','Middle','Ring','Little','Thumb')]
    radii=[math.hypot(p.x-v.x,p.y-v.y) for p in tip]
    left=get('L_Hand').translation
    samples.append([math.degrees(math.acos(max(-1,min(1,axis.z)))),(v-prev).length() if prev else 0.,(v-u.Vector(*land[i]['cup'])).length(),53.5-v.y-4.3,53.5-left.y, min(radii),max(radii)])
    prev=v;feet.append([get(n+'_Foot').translation.to_tuple() for n in ('L','R')])
swing=max(math.dist(v[i],feet[0][i]) for v in feet for i in (0,1))
def span(i):return [round(min(s[i] for s in samples),4),round(max(s[i] for s in samples),4)]
results=dict(cuts=cuts,tracks=tracks,frames=len(samples),cup_angle_deg=span(0),cup_motion_cm_per_frame=span(1),cup_trajectory_error_cm=span(2),cup_clearance_to_desk_cm=span(3),left_wrist_to_desk_cm=span(4),outer_finger_joint_radius_cm=[span(5)[0],span(6)[1]],ankle_slide_cm=round(swing,4),autoplay=players[0].get_actor_label())
print('NATIVE_OFFICE_MEASUREMENTS',results)
assert span(0)[1]<1 and span(1)[1]<.35 and span(2)[1]<.2 and span(3)[0]>10 and swing<.2,results
(S/'office_verification.json').write_text(json.dumps(results,indent=2))
