"""Stage the maintenance bay on a copy of the playable Ruby map."""
from pathlib import Path
import json, math, unreal as u
S=Path(__file__).resolve().parents[1]/'Source'
B='/Game/AetherMecha/Cinematics/RefluxCity/AlOffice'
M=B+'/L_TheRuby_AlOffice';Q='/Game/AetherMecha/Environments/RefluxCity/JaysQuarters/Materials/MI_Q_'
E=u.EditorAssetLibrary; T=u.AssetToolsHelpers.get_asset_tools(); ed=u.get_editor_subsystem(u.LevelEditorSubsystem)
A=u.get_editor_subsystem(u.EditorActorSubsystem); UE=u.get_editor_subsystem(u.UnrealEditorSubsystem)
V=u.Vector;R=u.Rotator
def load(p):
    obj=E.load_asset(p);assert obj,p;return obj
def W(x,y,z):return V(1530-x,335-y,1.3+z)
assert ed.load_level('/Game/AetherMecha/Environments/RefluxCity/TheRuby/L_RefluxCity_TheRuby')
assert u.EditorLoadingAndSavingUtils.save_map(UE.get_editor_world(),M)
assert ed.load_level(M)
for a in A.get_all_level_actors():
    n=a.get_actor_label();x,y,z=a.get_actor_location().to_tuple()
    if isinstance(a,u.LevelSequenceActor):
        p=a.playback_settings;p.auto_play=False;a.set_editor_property('playback_settings',p)
    if n=='Machinist task light':a.light_component.set_intensity(0.)
    if n=='House choreography - soundtrack beat grid':a.set_editor_property('house_show',None)
    if isinstance(a,u.AmbientSound):
        c=a.audio_component;c.set_auto_activate(False)
    if '02 Machine Shop' in str(a.get_folder_path()) and 1380<x<1680 and 260<y<401 and (n in ('Workbench top','Bench support','Bench vice','Bench scope 1','Task lamp 1','Task lamp diffuser 1') or n.startswith(('Parts bin 1-','Parts bin lip 1-','Task light suspension 1 '))):
        A.destroy_actor(a)
    if isinstance(a,u.PlayerStart):
        v=W(-62,226,98);a.set_actor_location_and_rotation(v,u.MathLibrary.find_look_at_rotation(v,W(-28,50,98)),False,True)
def spawn(cls,label,loc=(0,0,0),group='Set',yaw=180):
    a=A.spawn_actor_from_class(cls,W(*loc),R(yaw=yaw));a.set_actor_label(label);a.set_folder_path('Al Office/'+group);return a
def sm(n,asset,pos=(0,0,0),scale=None,mat=None,yaw=180):
    a=spawn(u.StaticMeshActor,n,pos,yaw=yaw);c=a.static_mesh_component;c.set_mobility(u.ComponentMobility.MOVABLE);c.set_static_mesh(load(asset))
    if scale:a.set_actor_scale3d(V(*scale))
    if mat:c.set_material(0,load(mat))
    return a
def panel(n,xyz,size,mat='Iron',yaw=180):
    return sm(n,'/Engine/BasicShapes/Cube',xyz,[i/100 for i in size],Q+mat,yaw)
for x in (-151,151):
    panel('Salvaged office partition',(x,29,120),(5,260,240),'GreyEnamel')
    panel('Iron kick panel',(x-math.copysign(3,x),29,36),(1.5,260,72))
    for y in (-78,-15,48,111):panel('Panel joint',(x-math.copysign(3,x),y,155),(2,1.5,168),'Oxide')
for x,w in ((-132,38),(69,163)):
    panel('Door surround',(x,159,122),(w,7,244),'MachineLacquer')
panel('Door lintel',(-63,159,228),(101,7,31),'GreyEnamel')
for x in (-114,-12):panel('Worn doorway jamb',(x,156,104),(3,8,208),'Oxide')
panel('Door parked against partition',(-129,113,103),(4,93,204),'Olive',162)
panel('Back wall rib',(-138,-100,111),(8,8,222),'Oxide')
panel('Extractor casing',(-85,-101,171),(77,7,31),'Iron')
for j in range(9):panel('Extractor louvre',(-85,-96,158+j*3),(69,3,1.2),'GreyEnamel')
panel('Service board',(22,-100,149),(88,3,40),'Olive')
def text_sign(text,loc,size):
    a=spawn(u.TextRenderActor,'Office stencil '+text,loc,yaw=-90)
    t=a.text_render;t.set_text(text);t.set_world_size(size);t.set_horizontal_alignment(u.HorizTextAligment.EHTA_CENTER);t.set_text_render_color(u.Color(201,180,134,255))
text_sign('THE RUBY   /   SERVICE', (22,-98,155),5.2)
text_sign('BENCH   02     /     A. L.', (22,-98,145),3.5)
for part in ('Chair','Workdesk','Monitors','Tofu','Deskwork','Spares','BenchClutter'):
    sm('Al | '+part,B+'/Props/SM_Al_'+part)
pig_base=sm('Desk | pig mascot',B+'/Props/SM_Al_PigBase',(-49.1,103.1,75.25))
pig=sm('Al | spring pig and balanced marker',B+'/Props/SM_Al_PigHead')
pig.attach_to_component(pig_base.root_component,'',u.AttachmentRule.SNAP_TO_TARGET,u.AttachmentRule.SNAP_TO_TARGET,u.AttachmentRule.SNAP_TO_TARGET,False)
pig.root_component.set_relative_location(V(0,0,7.7),False,False)
for part in (pig_base,pig):part.static_mesh_component.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
al=spawn(u.SkeletalMeshActor,'Al | maintenance chief',group='Performance')
mesh=al.skeletal_mesh_component;mesh.set_skeletal_mesh_asset(load('/Game/AetherMecha/Characters/Al/SK_Al'))
anim=load(B+'/Performance/A_Al_Office')
mesh.set_animation_mode(u.AnimationMode.ANIMATION_SINGLE_NODE); ad=mesh.get_editor_property('animation_data');ad.anim_to_play=anim;ad.saved_playing=False;mesh.set_editor_property('animation_data',ad)
mesh.set_editor_property('visibility_based_anim_tick_option',u.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
cup=sm('Al | white lidded coffee',B+'/Props/SM_Al_LiddedCup')
cup.static_mesh_component.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
pose=u.AnimPoseExtensions.get_anim_pose_at_time(anim,0,u.AnimPoseEvaluationOptions())
bone='J_Bip_R_Hand';bt=u.AnimPoseExtensions.get_bone_pose(pose,bone,u.AnimPoseSpaces.WORLD)
rel=bt.inverse_transform_location(V(*json.loads((S/'seated_targets.json').read_text())[0]['cup']))
cup.attach_to_component(mesh,bone,u.AttachmentRule.SNAP_TO_TARGET,u.AttachmentRule.SNAP_TO_TARGET,u.AttachmentRule.SNAP_TO_TARGET,False)
cup.root_component.set_relative_location(rel,False,False)
cup.root_component.set_relative_rotation((u.Quat(-bt.rotation.x,-bt.rotation.y,-bt.rotation.z,bt.rotation.w)*u.Rotator(yaw=180).quaternion()).rotator(),False,False)
cup.root_component.set_relative_scale3d(V(*(1/v for v in bt.scale3d.to_tuple())))
def lamp(n,src,dst,cd,col,ang,shadow=False):
    a=spawn(u.SpotLight,n,src,'Lighting');a.set_actor_rotation(u.MathLibrary.find_look_at_rotation(W(*src),W(*dst)),False)
    c=a.light_component;c.set_mobility(u.ComponentMobility.MOVABLE);c.set_editor_property('intensity_units',u.LightUnits.CANDELAS);c.set_intensity(cd);c.set_light_color(u.LinearColor(*col,1));c.set_editor_property('attenuation_radius',380);c.set_editor_property('source_radius',7.);c.set_editor_property('inner_cone_angle',ang*.55);c.set_editor_property('outer_cone_angle',ang);c.set_cast_shadows(shadow)
lamp('Amber | gooseneck desk practical',(50,-19,103),(26,34,75),59,(1,.51,.22),76,True)
lamp('Amber | bounce from desk',(-51,54,153),(2,1,103),42,(1,.70,.43),62,True)
lamp('CRT | twin screens',(73,3,121),(0,2,111),28,(.40,.73,1),59)
lamp('Club corridor | filtered spill',(-79,166,174),(-44,11,78),85,(.36,.38,.86),54,True)
lamp('Amber | spares cage',(-62,-47,177),(-36,-98,102),48,(1,.54,.27),68)
lamp('Blue | wall reflection',(96,-44,170),(0,-19,115),16,(.40,.63,.85),62)
seq=T.create_asset('LS_AlOffice',B+'/Edit',u.LevelSequence,u.LevelSequenceFactoryNew());assert seq
binds={}
def bind(a):
    if a not in binds:binds[a]=seq.add_possessable(a)
    return binds[a]
def sec(tr,begin,stop):
    s=tr.add_section();s.set_range(begin,stop);return s
seq.set_clock_source(u.UpdateClockSource.AUDIO)
rate=48000;seq.set_tick_resolution_directly(u.FrameRate(rate,1));seq.set_display_rate(u.FrameRate(rate,1))
waves={n:load(B+'/Audio/SW_'+n) for n in ('Al','Yeah','Check','ThroughDoor')}
alen=round(waves['Al'].duration*rate);last=alen+round(waves['Check'].duration*rate)
black=math.ceil(last/2000)+18;end=black+6
al_voice=spawn(u.TargetPoint,'Voice | Al at desk',(0,6,112),'Sound')
jay_voice=spawn(u.TargetPoint,'Voice | Jay in doorway',(-68,147,151),'Sound')
club=spawn(u.TargetPoint,'Music | behind corridor door',(-96,207,134),'Sound')
audio=[]
for a,n,title,start,stop,gain in [(al_voice,'Al','01  Al / full desk take',0,alen,1.),(jay_voice,'Yeah','02  Jay / yeah yeah',288000,288000+round(waves['Yeah'].duration*rate),.89),(jay_voice,'Check','03  Jay / check it out',alen,last,.95),(club,'ThroughDoor','04  The Ruby / through the door',0,black*2000,.67)]:
    tr=bind(a).add_track(u.MovieSceneAudioTrack);tr.set_display_name(title)
    s=sec(tr,start,stop);s.set_sound(waves[n]);s.set_range(start,stop)
    s.set_override_attenuation(True);s.set_attenuation_settings(load(B+'/Audio/ATT_OfficeVoices'))
    volume=s.get_all_channels()[0];volume.set_default(gain)
    if n=='ThroughDoor':
        for i,v in [(0,gain),(last,gain),(stop-1,0.)]:volume.add_key(u.FrameNumber(i),v,interpolation=u.MovieSceneKeyInterpolation.LINEAR)
    audio.append([n,start,stop,gain])
seq.set_display_rate(u.FrameRate(24,1));seq.set_playback_start(-18);seq.set_playback_end(end)
seq.set_work_range_start(0);seq.set_work_range_end(end/24);seq.set_view_range_start(0);seq.set_view_range_end(end/24)
take=sec(bind(al).add_track(u.MovieSceneSkeletalAnimationTrack),0,end);p=take.params;p.animation=anim;take.params=p
wobble=sec(bind(pig).add_track(u.MovieScene3DTransformTrack),0,end).get_all_channels()
for ch,val in zip(wobble,[0.,0.,7.7,0.,0.,0.,1.,1.,1.]):ch.set_default(val)
for frame in range(0,end,2):
    t=max(0.,frame/24-6.19);amount=1.05*math.exp(-2.2*t)*math.sin(13*t)
    wobble[4].add_key(u.FrameNumber(frame),amount,interpolation=u.MovieSceneKeyInterpolation.LINEAR)
cuts=seq.add_track(u.MovieSceneCameraCutTrack)
shots=[('Doorway | bench and monitors',0,80,(-64,194,135),(-61,189,134),(37,25,70),24.,7.1),
       ('At the desk | breakfast and reboot',80,end,(-56,120,120),(-53,115,119),(-2,7,103),36.,5.6)]
for n,start,stop,src,dst,look,mm,ap in shots:
    cam=spawn(u.CineCameraActor,n,src,'Cameras');c=cam.get_cine_camera_component()
    film=c.filmback;film.sensor_width=36.;film.sensor_height=20.25;c.filmback=film;c.current_focal_length=mm;c.current_aperture=ap
    look_settings=c.get_editor_property('post_process_settings')
    for field,val in [('auto_exposure_bias',-1.35),('vignette_intensity',.23),('motion_blur_amount',.10)]:
        look_settings.set_editor_property('override_'+field,True);look_settings.set_editor_property(field,val)
    c.set_editor_property('post_process_settings',look_settings);c.set_editor_property('post_process_blend_weight',1.)
    fs=c.focus_settings;fs.focus_method=u.CameraFocusMethod.MANUAL;fs.manual_focus_distance=(W(*src)-W(0,4,114)).length();c.focus_settings=fs
    b=bind(cam);ch=sec(b.add_track(u.MovieScene3DTransformTrack),start,stop).get_all_channels()
    for chan in ch[6:]:chan.set_default(1.)
    for f in sorted({start,stop-1,*range(start,stop,8)}):
        t=(f-start)/(stop-1-start);t=t*t*(3-2*t);pos=W(*[x+(y-x)*t for x,y in zip(src,dst)]);rot=u.MathLibrary.find_look_at_rotation(pos,W(*look))
        if f==start:
            cam.set_actor_location_and_rotation(pos,rot,False,True)
            if start==0:UE.set_level_viewport_camera_info(pos,rot)
        for chan,v in zip(ch,[pos.x,pos.y,pos.z,0.,rot.pitch,rot.yaw]):chan.add_key(u.FrameNumber(f),v,interpolation=u.MovieSceneKeyInterpolation.LINEAR)
    sec(cuts,-18 if start==0 else start,stop).set_camera_binding_id(seq.get_binding_id(b))
fade=sec(seq.add_track(u.MovieSceneFadeTrack),-18,end).get_all_channels()[0]
for f,v in [(-18,1.),(-1,1.),(0,0.),(black-1,0.),(black,1.)]:fade.add_key(u.FrameNumber(f),v,interpolation=u.MovieSceneKeyInterpolation.CONSTANT)
player=spawn(u.LevelSequenceActor,'Al office | autoplay',group='Edit');player.set_sequence(seq)
p=player.playback_settings;p.auto_play=True;p.hide_player=True;p.hide_hud=True;p.disable_movement_input=True;p.disable_look_at_input=True;player.set_editor_property('playback_settings',p)
assert E.save_loaded_asset(seq,False);assert ed.save_current_level()
(S/'cues.json').write_text(json.dumps(dict(sample_rate=rate,display_rate=24,end_frame=end,black_frame=black,tracks=audio,camera_cut=80),indent=2))
print('AL_OFFICE_SAVED',audio,black,end)
