"""Silent loop for the in-world local television service. Record the anchor in engine."""
import sys, math
from pathlib import Path
import unreal as u
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from assets import B, E,load,new,save,dream,imp
A=u.get_editor_subsystem(u.EditorActorSubsystem);L=u.get_editor_subsystem(u.LevelEditorSubsystem)
V=u.Vector;R=u.Rotator
level=B+'/L_RCN_NightDesk';N=96
if E.does_asset_exist(level):
    assert L.load_level(level)
    for a in A.get_all_level_actors():
        if 'NightDesk' in map(str,a.tags):A.destroy_actor(a)
else:assert L.new_level(level,False)
def spawn(cls,label,v,rot=None):
    a=A.spawn_actor_from_class(cls,v,rot or R());a.set_actor_label(label);a.tags=['NightDesk'];return a
anchor=spawn(u.SkeletalMeshActor,'RCN lower ward correspondent',V())
from correspondent import build as build_correspondent
mesh=build_correspondent()
sk=anchor.skeletal_mesh_component;sk.set_skeletal_mesh_asset(mesh);sk.set_forced_lod(1)
pose=u.AnimPoseExtensions.get_reference_pose(mesh.skeleton)
def bone(name,space):
    return u.AnimPoseExtensions.get_bone_pose(pose,name,space)
ls=u.AnimPoseSpaces.LOCAL;ws=u.AnimPoseSpaces.WORLD
from desk_wardrobe import dress
dress(anchor,sk,pose,spawn)
eye=(bone('J_Adj_L_FaceEye',ws).translation+bone('J_Adj_R_FaceEye',ws).translation)*.5
head=bone('J_Bip_C_Head',ws).translation
forward=V(0,1 if eye.y>head.y else -1,0);print('NEWS ANCHOR',eye,head,forward,[str(n) for n in mesh.get_all_morph_target_names() if 'MTH' in str(n)])
seq=new('LS_RCN_NightDesk',u.LevelSequence,u.LevelSequenceFactoryNew())
for b in seq.get_bindings():b.remove()
for tr in seq.get_tracks():seq.remove_track(tr)
seq.set_display_rate(u.FrameRate(24,1));seq.set_playback_start(0);seq.set_playback_end(N)
factory=u.AnimSequenceFactory();factory.target_skeleton=mesh.skeleton
clip=new('A_RCN_LowerWardReport',u.AnimSequence,factory);c=clip.controller
c.open_bracket('Silent report from the lower ward',False);c.remove_all_bone_tracks(False);c.set_frame_rate(u.FrameRate(120,1),False);c.set_number_of_frames(u.FrameNumber(120),False);c.set_frame_rate(u.FrameRate(24,1),False);c.set_number_of_frames(u.FrameNumber(N),False)
for name in ('J_Bip_C_Chest','J_Bip_C_Neck','J_Bip_C_Head','J_Bip_L_UpperArm','J_Bip_R_UpperArm','J_Bip_L_LowerArm','J_Bip_R_LowerArm'):
    rest=bone(name,ls);world=bone(name,ws).rotation;rots=[]
    for f in range(N+1):
        t=f/N*2*math.pi
        if 'Arm' in name:
            endpoint=bone(name.replace('UpperArm','LowerArm') if 'Upper' in name else name.replace('LowerArm','Hand'),ws).translation-bone(name,ws).translation
            angle=(57 if 'Upper' in name else 2)*(-1 if endpoint.x<0 else 1)
            # Positive Unreal pitch raises +X. Lower the arm toward the ground.
            off=R(pitch=-angle).quaternion()
        else:
            amount=.9 if 'Head' in name else .38 if 'Neck' in name else .20
            off=R(pitch=amount*(2.1*math.sin(2*t)+.7*math.sin(5*t)),yaw=amount*(4.3*math.sin(t)+1.3*math.sin(2*t+.6)),roll=.6*math.sin(t)*amount).quaternion()
        rot=rest.rotation*(u.Quat(-world.x,-world.y,-world.z,world.w)*off*world)
        rots.append(rot)
    c.add_bone_curve(name,False);c.set_bone_track_keys(name,[rest.translation]*(N+1),rots,[rest.scale3d]*(N+1),False)
import re
forms=[('A',3,2.7,.78),('I',7,2.1,.55),('O',12,3.2,.75),('E',18,2.5,.58),('U',22,2.3,.55),('A',29,4.1,.89),('I',35,1.9,.58),('O',40,3.1,.70),('A',48,2.6,.76),('E',55,4,.66),('I',62,2,.52),('A',66,2.9,.76),('U',71,2.8,.57),('O',77,2.9,.81),('A',83,2.5,.76),('E',87,2,.60)]
for raw in mesh.get_all_morph_target_names():
    name=str(raw);m=re.search(r'Fcl_MTH_([AIUEO])$',name,re.I)
    if not m and not name.endswith('Fcl_EYE_Close'):continue
    ident=u.AnimationCurveIdentifier();ident.set_curve_identifier(name,u.RawCurveTrackTypes.RCT_FLOAT)
    if not u.AnimationLibrary.does_curve_exist(clip,name,u.RawCurveTrackTypes.RCT_FLOAT):c.add_curve(ident,4,False)
    ks=[]
    for f in range(N+1):
        val=max([amp*math.exp(-((f-center)/width)**2) for ch,center,width,amp in forms if m and ch==m.group(1).upper()] or [math.exp(-((f-44)/1.9)**2)])
        ks.append(u.RichCurveKey(time=f/24,value=val,interp_mode=u.RichCurveInterpMode.RCIM_LINEAR))
    c.set_curve_keys(ident,ks,False)
c.close_bracket(False);save(clip)
sk.set_animation_mode(u.AnimationMode.ANIMATION_SINGLE_NODE);sk.set_animation(clip)
s=seq.add_possessable(anchor).add_track(u.MovieSceneSkeletalAnimationTrack).add_section();s.set_range(0,N);p=s.params;p.animation=clip;s.params=p
target=eye+V(0,0,-7.7);where=target+forward*112+V(3,0,0)
cam=spawn(u.CineCameraActor,'Night desk / locked camera',where,u.MathLibrary.find_look_at_rotation(where,target))
cc=cam.get_cine_camera_component();fb=cc.filmback;fb.sensor_width=36;fb.sensor_height=36;cc.filmback=fb;cc.current_focal_length=78;cc.current_aperture=8
fs=cc.focus_settings;fs.manual_focus_distance=112;cc.focus_settings=fs
b=seq.add_possessable(cam);s=seq.add_track(u.MovieSceneCameraCutTrack).add_section();s.set_range(0,N);s.set_camera_binding_id(seq.get_binding_id(b))
def light(label,p,power,col,w):
    a=spawn(u.RectLight,label,p,u.MathLibrary.find_look_at_rotation(p,eye))
    c=a.light_component;c.set_mobility(u.ComponentMobility.MOVABLE);c.set_intensity_units(u.LightUnits.CANDELAS);c.set_intensity(power);c.set_light_color(u.LinearColor(*col,1));c.set_source_width(w);c.set_source_height(w);c.set_attenuation_radius(480)
light('Desk softbox',eye+forward*81+V(-51,0,39),11,(.94,.73,.58),58)
light('Tube fill',eye+forward*65+V(48,0,2),6,(.32,.85,1),33)
light('Copper edge',eye-forward*46+V(21,0,35),21,(1,.18,.045),23)
def bar(label,x,y,z,scale,mat):
    a=spawn(u.StaticMeshActor,label,V(x,y,z));mc=a.static_mesh_component;mc.set_static_mesh(load('/Engine/BasicShapes/Cube'));mc.set_material(0,load(dream+'/Materials/M_'+mat));a.set_actor_scale3d(V(*scale))
back=eye-forward*52
bar('Soundproof liner',back.x,back.y,back.z,(2,.08,1.5),'RailRoof')
for j in range(12):
    bar('Console louvre',back.x,back.y+forward.y*6,back.z-40+j*8,(1.9,.045,.008),'TrainNickel')
for i,x in enumerate([-44,-36,27,49]):
    bar('Relay rack light',x,back.y+forward.y*11,back.z,(.014,.034,.86),'NeonJade' if i%2 else 'Amber')
pp=spawn(u.PostProcessVolume,'Control booth exposure',V());pp.set_editor_property('unbound',True);v=pp.settings
for k,val in dict(auto_exposure_min_brightness=0.,auto_exposure_max_brightness=0.,auto_exposure_bias=-1.60,bloom_intensity=.23).items():v.set_editor_property('override_'+k,True);v.set_editor_property(k,val)
pp.settings=v
save(seq);assert L.save_current_level()
cfg=new('MRQ_RCN_Studio',u.MoviePipelinePrimaryConfig,u.MoviePipelinePrimaryConfigFactory())
o=cfg.find_or_add_setting_by_class(u.MoviePipelineOutputSetting);o.output_directory=u.DirectoryPath(str(here.parent/'Frames/Newsroom'));o.output_resolution=u.IntPoint(640,640);o.file_name_format='{frame_number}';o.zero_pad_frame_numbers=4;o.output_frame_step=2
cfg.find_or_add_setting_by_class(u.MoviePipelineDeferredPassBase);cfg.find_or_add_setting_by_class(u.MoviePipelineImageSequenceOutput_PNG)
aa=cfg.find_or_add_setting_by_class(u.MoviePipelineAntiAliasingSetting);aa.engine_warm_up_count=14;aa.render_warm_up_count=6
save(cfg);print('NIGHT DESK READY')
