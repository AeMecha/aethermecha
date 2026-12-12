"""Reopen the saved scene and check the actual Sequencer data, hover and final optical axis."""
import unreal as u, math
B='/Game/AetherMecha/Environments/BeachNight'
E=u.EditorAssetLibrary
assert u.get_editor_subsystem(u.LevelEditorSubsystem).load_level(B+'/L_Beach_Night')
s=E.load_asset(B+'/Edit/LS_Beach_OrangeLight')
assert s.get_display_rate().numerator==24 and s.get_playback_end()==2112
actors=u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()
player=next(a for a in actors if isinstance(a,u.LevelSequenceActor))
assert player.get_sequence()==s and player.playback_settings.auto_play
cuts=sorted((sec.get_start_frame(),sec.get_end_frame()) for tr in s.find_tracks_by_type(u.MovieSceneCameraCutTrack) for sec in tr.get_sections())
assert cuts==[(0,162),(162,318),(318,2112)],cuts
sounds=sorted((sec.get_start_frame(),sec.get_end_frame(),sec.get_sound().get_name()) for tr in s.find_tracks_by_type(u.MovieSceneAudioTrack) for sec in tr.get_sections())
assert sounds==[(0,2112,'SW_StrandAndBreeze'),(1056,2112,'SW_StrangeWorld_Entrance')],sounds
def chans(label):
    b=next(b for b in s.get_bindings() if str(b.get_display_name()).startswith(label))
    return b.find_tracks_by_type(u.MovieScene3DTransformTrack)[0].get_sections()[0].get_all_channels()
def knots(ch):
    return {k.get_time().frame_number.value:k.get_value() for k in ch.get_keys()}
orb=[knots(c) for c in chans('Silent orange light')]
for i in (0,1,2,6,7,8):
    assert abs(orb[i][816]-orb[i][1056]) < .000001
    assert all(abs(value-orb[i][816])<.000001 for f,value in orb[i].items() if 816<=f<=1056)
for i in (6,7,8):
    assert max(abs(value-orb[i][1056]) for f,value in orb[i].items() if f>1056)<.00001
assert orb[2][816]>orb[2][288]+900 and abs(orb[1][1056])>9500
assert all(orb[2][b]>orb[2][a] for a,b in [(1056,1128),(1128,1200),(1200,1284),(1284,1398)])
assert orb[2][1284]>100000 and orb[2][1440]>1e7
fade=s.find_tracks_by_type(u.MovieSceneFadeTrack)[0].get_sections()[0]
opacity=knots(fade.get_all_channels()[0])
assert opacity[0]==opacity[2004]==0 and opacity[2107]==opacity[2112]==1
dest=u.Vector(*(orb[i][2112] for i in range(3)))
cam=[knots(c) for c in chans('03 |')]
cam_pos=u.Vector(*(cam[i][2112] for i in range(3)))
aim=u.MathLibrary.find_look_at_rotation(cam_pos,dest)
aim_error=math.hypot(aim.pitch-cam[4][2112],aim.yaw-cam[5][2112])
assert aim_error<.001,aim_error
assert 2004-1284==30*24 and cam[2][2004]-cam[2][1284]>2.e6
sky=E.load_asset(B+'/Materials/M_AstralSky')
assert not any(t.get_name()=='T_StellarPanorama' for t in u.MaterialEditingLibrary.get_used_textures(sky))
for tr in s.find_tracks_by_type(u.MovieSceneAudioTrack):
    sec=tr.get_sections()[0];duration=sec.get_sound().duration
    assert abs(duration-(sec.get_end_frame()-sec.get_start_frame())/24)<.025,(duration,sec.get_start_frame())
for who in ['Jay','Neoma']:
    a=next(a for a in actors if a.get_actor_label().startswith(who+' |'))
    anim=E.load_asset(B+'/Performances/A_'+who+'_Beach')
    assert abs(anim.get_play_length()-60)<.02 and anim.get_editor_property('skeleton')==a.skeletal_mesh_component.get_skeletal_mesh_asset().skeleton
    mesh=a.skeletal_mesh_component.get_skeletal_mesh_asset()
    assert mesh.get_name()=='SK_'+who+'_BeachPortrait'
    names=list(mesh.get_all_morph_target_names())
    for suffix in ('Fcl_MTH_Up','Fcl_BRW_Surprised'):
        morph=next(n for n in names if str(n).endswith(suffix))
        times,values=u.AnimationLibrary.get_float_keys(anim,morph)
        assert len(times)>5 and max(values)>.09
    eye=next(n for n in a.skeletal_mesh_component.get_skeletal_mesh_asset().get_all_morph_target_names() if str(n).endswith('Fcl_EYE_Close'))
    times,values=u.AnimationLibrary.get_float_keys(anim,eye);assert max(values)>.95 and len(times)>30
    print('NATIVE_BLINK_TRACK',who,len(times))
for q,width in [('Review',1920),('UHD',3840)]:
    preset=E.load_asset(B+'/Edit/MRQ_Beach_'+q)
    settings=preset.find_setting_by_class(u.MoviePipelineOutputSetting)
    assert settings.output_resolution.x==width and settings.output_frame_step==1
print('BEACH_REOPEN_CHECKED',cuts,sounds,'hover frames',1056-816,'horizon aim error in degrees',aim_error)

# Read back native foliage components and each character's actual screen position at the cuts.
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from brush_layout import placements
components=[c for a in actors if isinstance(a,u.InstancedFoliageActor) for c in a.get_components_by_class(u.InstancedStaticMeshComponent)]
for plant,stand in placements().items():
    count=sum(c.get_instance_count() for c in components if c.static_mesh and c.static_mesh.get_name()=='SM_'+plant)
    assert count==len(stand),(plant,count,len(stand))
    print('SAVED_FOLIAGE',plant,count)
cast={who:next(a for a in actors if a.get_actor_label().startswith(who+' |')) for who in ('Jay','Neoma')}
separation=(cast['Jay'].get_actor_location()-cast['Neoma'].get_actor_location()).length2d()
assert 57 < separation < 63,separation
assert not any(c.static_mesh and c.static_mesh.get_name()=='SM_SawPalmetto' and c.get_instance_count() for c in components)
delta=cast['Jay'].get_actor_location()-cast['Neoma'].get_actor_location()
along_beach=u.Vector(-math.sin(math.radians(5.)), -math.cos(math.radians(5.)),0.)
assert abs(delta.dot(along_beach))<2.5
print('SEAT_SPACING_CM',separation,'stagger',delta.dot(along_beach))
def bone(who,name,t):
    anim=E.load_asset(B+'/Performances/A_'+who+'_Beach')
    pose=u.AnimPoseExtensions.get_anim_pose_at_time(anim,t,u.AnimPoseEvaluationOptions())
    return u.AnimPoseExtensions.get_bone_pose(pose,'J_Bip_'+name,u.AnimPoseSpaces.WORLD)
# Check the single uninterrupted camera binding in front of them and through to the reverse.
cam=[knots(c) for c in chans('03 |')]
assert -cam[1][408]>160 and -cam[1][816]<-300 and cam[0][624]<-240
assert all(cam[0][f]<-75 for f in range(318,1057,2))
assert max(abs(cam[5][f+2]-cam[5][f]) for f in range(318,1056,2))<1.8
assert max(math.dist([cam[i][f] for i in range(3)],[cam[i][f+2] for i in range(3)]) for f in range(318,1056,2))<8.8
for f in (360,432,480,534,600,672,744,816,1056):
    loc=u.Vector(*(cam[i][f] for i in range(3)));r=u.Rotator(pitch=cam[4][f],yaw=cam[5][f])
    right=u.MathLibrary.get_right_vector(r);forward=u.MathLibrary.get_forward_vector(r)
    screen={}
    for who,actor in cast.items():
        offset=actor.get_actor_transform().transform_location(bone(who,'C_Head',f/24).translation)-loc
        screen[who]=offset.dot(right)/offset.dot(forward)
    if f<=480:assert screen['Jay']<screen['Neoma']-.055,(f,screen)
    if f>=744:assert screen['Jay']>screen['Neoma']+.09,(f,screen)
    print('SCREEN_ORDER',f,screen)
# Read back the solve on the imported skeleton at each camera angle and at lift-off.
neoma=E.load_asset(B+'/Performances/A_Neoma_Beach')
from coast import height
for side in ('L','R'):
    anchors=[]
    for t in (0.,15.,20.,24.,28.,33.,44.,51.):
        pose=u.AnimPoseExtensions.get_anim_pose_at_time(neoma,t,u.AnimPoseEvaluationOptions())
        def joint(name):
            return u.AnimPoseExtensions.get_bone_pose(pose,'J_Bip_'+side+'_'+name,u.AnimPoseSpaces.WORLD).translation
        hip,knee,heel=(joint(n) for n in ('UpperLeg','LowerLeg','Foot'))
        femur=knee-hip;shin=heel-knee
        flex=math.degrees(math.acos(max(-1.,min(1.,femur.dot(shin)/(femur.length()*shin.length())))))
        assert 6.<flex<15. and heel.y-hip.y>74 and abs(heel.x-hip.x)<7,(side,t,flex,heel,hip)
        hand=joint('Hand')
        world=cast['Neoma'].get_actor_transform().transform_location(hand)
        above=world.z-height(world.x,-world.y)
        assert abs(hand.x)>19 and -12<hand.y<0 and 1.3<above<5.8,(side,t,hand,above)
        anchors.append((hand,heel))
    assert max((p[n]-anchors[0][n]).length() for p in anchors for n in (0,1))<.5
    print('LONG_SEAT',side,'knee flexion',round(flex,2),'wrist above sand',round(above,2))
for who in cast:
    for side in 'LR':
        a=bone(who,side+'_Hand',7).translation
        delta=(a-bone(who,side+'_Hand',21).translation).length()
        if who=='Neoma' or side=='R':assert delta<.5,(who,side,delta)
        else:assert delta>1.,(who,side,delta)
        pose=u.AnimPoseExtensions.get_anim_pose_at_time(E.load_asset(B+'/Performances/A_'+who+'_Beach'),21.,u.AnimPoseEvaluationOptions())
        finger=u.AnimPoseExtensions.get_bone_pose(pose,'J_Bip_'+side+'_Ring2',u.AnimPoseSpaces.LOCAL)
        rest=u.AnimPoseExtensions.get_ref_bone_pose(pose,'J_Bip_'+side+'_Ring2',u.AnimPoseSpaces.LOCAL)
        dot=abs(sum(getattr(finger.rotation,n)*getattr(rest.rotation,n) for n in 'xyzw'))
        degrees=2*math.degrees(math.acos(min(1,dot)))
        assert degrees>3.,(who,side,degrees)
        print('ARM_AND_FINGER',who,side,delta,degrees)
orb_actor=next(a for a in actors if a.get_actor_label().startswith('Silent orange light |'))
halo=next(a for a in actors if a.get_actor_label().startswith('Amber corona |'))
assert halo.get_attach_parent_actor()==orb_actor
assert halo.static_mesh_component.get_material(0).get_name()=='M_AmberCorona'
print('COAST_AND_PERFORMANCE_VERIFIED')
