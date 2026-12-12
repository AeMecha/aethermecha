"""Build the strand, cameras, and the beach master cut. Coordinates below are cm down-beach."""
from pathlib import Path
import unreal as u, json, sys, math
D=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(D/'Authoring'))
from coast import height, shore
from flight import origin, summit, location
from brush_layout import placements
from shore_camera import SHOTS, JAY, NEOMA, seaside_camera
B='/Game/AetherMecha/Environments/BeachNight'
render=Path('/mnt/MECHA/AetherMecha/Renders/BeachNight')
E=u.EditorAssetLibrary; A=u.get_editor_subsystem(u.EditorActorSubsystem); levels=u.get_editor_subsystem(u.LevelEditorSubsystem); tools=u.AssetToolsHelpers.get_asset_tools()
V=u.Vector; R=u.Rotator
def at(p):return V(p[0],-p[1],p[2])
def asset(p):
    a=u.load_asset(p);assert a,p;return a
def spawn(cls,label,pos=(0,0,0),rot=None,folder='Shore'):
    a=A.spawn_actor_from_class(cls,at(pos),rot or R());a.set_actor_label(label);a.tags=['BeachNight'];a.set_folder_path(folder);return a
def static(label,model,material,pos=(0,0,0),scale=(1,1,1),folder='Shore'):
    a=spawn(u.StaticMeshActor,label,pos,folder=folder);c=a.static_mesh_component;c.set_mobility(u.ComponentMobility.MOVABLE)
    c.set_static_mesh(asset(model));c.set_material(0,asset(B+'/Materials/M_'+material));a.set_actor_scale3d(V(*scale));a.set_actor_enable_collision(False)
    return a
mapname=B+'/L_Beach_Night'
if E.does_asset_exist(mapname):
    assert levels.load_level(mapname)
    for act in A.get_all_level_actors():
        if 'BeachNight' in [str(x) for x in act.tags]: A.destroy_actor(act)
else: assert levels.new_level(mapname,False)
for mesh,mat,label in [('TidalStrand','TideAndShellSand','Shell strand and receding wash'),('SeaOats','WindBentOats','Wind on the foredune'),('ShellFragments','Shell','Broken surf shells'),('SaltScrub','MaritimeScrub','Low salt-pruned dune scrub'),('Spindrift','SaltSpray','Windblown salt at the breakers'),('WrackAndCockles','WrackLine','Cockle fragments and strandline debris'),('SwashShells','Cockle','Ribbed shells at the tide line')]:
    static(label,B+'/Meshes/SM_'+mesh,mat,scale=(1,-1,1))
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
old_fans=B+'/Meshes/FT_SawPalmetto'
if E.does_asset_exist(old_fans):u.InstancedFoliageActor.remove_all_instances(world,asset(old_fans))
for plant,positions in placements().items():
    ft=asset(B+'/Meshes/FT_'+plant)
    transforms=[u.Transform(at((x,y,z)),R(yaw=a),V(width,width,h)) for x,y,z,a,width,h in positions]
    u.InstancedFoliageActor.remove_all_instances(world,ft)
    u.InstancedFoliageActor.add_instances(world,ft,transforms)
    print('COASTAL_STAND',plant,len(positions))
dome=static('Cloudless maritime sky','/Engine/BasicShapes/Sphere','AstralSky',scale=(7000,7000,7000))
dome.static_mesh_component.set_cast_shadow(False)
mist=spawn(u.ExponentialHeightFog,'Maritime haze along the surf',(0,0,12),folder='Lighting').component
for k,v in dict(fog_density=.013,fog_height_falloff=.36,start_distance=375.,fog_max_opacity=.29,fog_cutoff_distance=210000.,fog_inscattering_luminance=u.LinearColor(.025,.040,.062,1)).items():mist.set_editor_property(k,v)
mist.set_second_fog_density(.0048)
mist.set_second_fog_height_falloff(.92)
mist.set_second_fog_height_offset(-104.)
post=spawn(u.PostProcessVolume,'Locked night exposure',folder='Lighting');post.set_editor_property('unbound',True)
pp=post.get_editor_property('settings')
for k,v in dict(dynamic_global_illumination_method=u.DynamicGlobalIlluminationMethod.NONE,reflection_method=u.ReflectionMethod.NONE,auto_exposure_min_brightness=0.,auto_exposure_max_brightness=0.,auto_exposure_bias=-.58,bloom_intensity=.32,vignette_intensity=.19,motion_blur_amount=0.0,ambient_occlusion_intensity=.8).items():
    pp.set_editor_property('override_'+k,True);pp.set_editor_property(k,v)
post.set_editor_property('settings',pp)
def lamp(label,cls,pos,target,intensity,color,soft=90):
    a=spawn(cls,label,pos,u.MathLibrary.find_look_at_rotation(at(pos),at(target)),'Lighting')
    l=a.light_component;l.set_mobility(u.ComponentMobility.MOVABLE);l.set_intensity(intensity);l.set_light_color(u.LinearColor(*color,1))
    if cls==u.RectLight:
        l.set_editor_property('source_width',soft);l.set_editor_property('source_height',soft*.74);l.set_editor_property('attenuation_radius',640);l.set_cast_shadows(False)
    return a
lamp('Moon beyond the surf',u.DirectionalLight,(-850,420,790),(0,0,0),.39,(.41,.61,1))
lamp('Sea bounce on faces',u.RectLight,(-95,195,155),(2,0,75),3.7,(.46,.66,1.),158)
lamp('Sand bounce',u.RectLight,(150,-65,165),(0,0,75),2.6,(.57,.69,1.),135)
lamp('Open sky on the dunes',u.DirectionalLight,(680,-320,390),(0,0,30),.18,(.42,.57,.93)).light_component.set_cast_shadows(False)
sand_fill=lamp('Pale shell bounce under the brow',u.DirectionalLight,(65,140,-65),(0,0,75),.24,(.64,.69,.86)).light_component
sand_fill.set_cast_shadows(False);sand_fill.set_editor_property('lighting_channels',u.LightingChannels(channel0=False,channel1=True,channel2=False))
rim=lamp('Low silver light across the strand',u.DirectionalLight,(-610,440,175),(0,0,60),.52,(.51,.72,1.)).light_component
rim.set_editor_property('light_source_angle',3.3)
def portrait_area(label,pos,target,intensity,tint,width):
    a=lamp(label,u.RectLight,pos,target,intensity,tint,width)
    a.light_component.set_editor_property('lighting_channels',u.LightingChannels(channel0=False,channel1=True,channel2=False))
    return a
portrait_area('Moon diffused by sea haze',(-128,143,173),(-5,1,74),5.6,(.62,.77,1.),128)
portrait_area('Edge of moon on hair and shoulders',(63,-96,143),(2,0,79),3.6,(.54,.72,1.),103)
warm=portrait_area('Reflected ember on their faces',(-68,157,100),(0,0,77),0.,(1.,.58,.37),104)
N=2112; seqname='LS_Beach_OrangeLight';sp=B+'/Edit/'+seqname
seq=E.load_asset(sp) if E.does_asset_exist(sp) else tools.create_asset(seqname,B+'/Edit',u.LevelSequence,u.LevelSequenceFactoryNew())
for t in list(seq.get_tracks()):seq.remove_track(t)
for binding in list(seq.get_bindings()):binding.remove()
seq.set_display_rate(u.FrameRate(24,1));seq.set_playback_start(0);seq.set_playback_end(N)
seq.set_work_range_start(0);seq.set_work_range_end(88);seq.set_view_range_start(0);seq.set_view_range_end(88)
for who,sk,x,y,angle in [('Jay','Jay/PreAetherMecha/SK_Jay_Pre_AetherMecha',*JAY,176),('Neoma','Neoma/SK_Neoma',*NEOMA,174)]:
    z=height(x,y)+json.loads((D/'Source'/(who+'_seat.json')).read_text())['vertical_cm']
    a=spawn(u.SkeletalMeshActor,who+' | stargazing',(x,y,z),R(yaw=angle),'Cast')
    comp=a.skeletal_mesh_component;comp.set_editor_property('lighting_channels',u.LightingChannels(channel0=True,channel1=True,channel2=False));comp.set_skeletal_mesh_asset(asset(B+'/Meshes/SK_'+who+'_BeachPortrait'));anim=asset(B+'/Performances/A_'+who+'_Beach')
    comp.set_forced_lod(1)
    comp.set_editor_property('visibility_based_anim_tick_option',u.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
    comp.set_animation_mode(u.AnimationMode.ANIMATION_SINGLE_NODE);comp.set_animation(anim)
    sec=seq.add_possessable(a).add_track(u.MovieSceneSkeletalAnimationTrack).add_section();sec.set_range(0,1440)
    params=sec.params;params.animation=anim;sec.params=params
for name,start,label in [('SW_StrandAndBreeze',0,'Surf and coastal breeze'),('SW_StrangeWorld_Entrance',1056,'strangeWorld | opening over surf')]:
    track=seq.add_track(u.MovieSceneAudioTrack);track.set_display_name(label);sec=track.add_section();sec.set_sound(asset(B+'/Audio/'+name));sec.set_range(start,N)
def ease(v):
    v=min(1,max(0,v));return v*v*(3-2*v)
def lerp(a,b,q):return a+(b-a)*q
def vec(a,b,q):return tuple(lerp(x,y,q) for x,y in zip(a,b))
orb=static('Silent orange light | position and physical radius','/Engine/BasicShapes/Sphere','SilentOrange',origin,scale=(.001,)*3,folder='Light on the horizon')
orb.static_mesh_component.set_cast_shadow(False)
corona=static('Amber corona | scattered light','/Engine/BasicShapes/Sphere','AmberCorona',origin,scale=(.001,)*3,folder='Light on the horizon')
corona.static_mesh_component.set_cast_shadow(False)
# The shell inherits the physical position and scale of the incandescent core.
corona.attach_to_actor(orb,'None',u.AttachmentRule.SNAP_TO_TARGET,u.AttachmentRule.SNAP_TO_TARGET,u.AttachmentRule.SNAP_TO_TARGET,False)
corona.root_component.set_relative_scale3d(V(3.25,3.25,3.25))
light=lamp('Orange light | local spill',u.PointLight,origin,(0,0,0),0,(1,.25,.028))
light.light_component.set_editor_property('attenuation_radius',1360);light.light_component.set_cast_shadows(False)
def transform(a,beg,end):
    b=seq.add_possessable(a);s=b.add_track(u.MovieScene3DTransformTrack).add_section();s.set_range(beg,end)
    ch=s.get_all_channels()
    for i,val in enumerate([0,0,0,0,0,0,1,1,1]):ch[i].set_default(val)
    return b,ch
def key(ch,f,v):ch.add_key(u.FrameNumber(int(f)),float(v),interpolation=u.MovieSceneKeyInterpolation.LINEAR)
def world_keys(ch,f,p):
    for i,v in enumerate(at(p).to_tuple()):key(ch[i],f,v)
def component_float(comp,binding,path,beg,end):
    b=seq.add_possessable(comp);b.set_parent(binding);tr=b.add_track(u.MovieSceneFloatTrack);tr.set_property_name_and_path(path,path);s=tr.add_section();s.set_range(beg,end);return s.get_all_channels()[0]
ob,och=transform(orb,0,N);lb,lch=transform(light,0,N)
warm_bind=seq.add_possessable(warm)
warm_channel=component_float(warm.light_component,warm_bind,'Intensity',0,N)
for f,v in [(0,0.),(288,0.),(382,2.7),(474,8.6),(588,11.0),(714,9.4),(816,10.2),(1056,10.2),(1128,5.9),(1248,.60),(1284,0.),(N,0.)]:
    key(warm_channel,f,v*.165)
power=component_float(light.light_component,lb,'Intensity',0,N)
mp=seq.add_track(u.MovieSceneMaterialParameterCollectionTrack);mp.set_editor_property('mpc',asset(B+'/Materials/MPC_BeachTime'));ms=mp.add_section();ms.set_range(0,N)
tick=seq.get_tick_resolution();tick_per_frame=tick.numerator/tick.denominator/24
def param(n,f,v):ms.add_scalar_parameter_key(n,u.FrameNumber(round(f*tick_per_frame)),float(v),u.MovieSceneKeyInterpolation.LINEAR)
param('TideSeconds',0,0);param('TideSeconds',N,88)
frames=sorted({0,287,288,816,1056,1440,N,*range(288,817,6),*range(1056,1297,2),*range(1296,1441,6)})
for f in frames:
    t=f/24;lit=ease((t-12)/12);p=location(t);fade=1.-ease((t-51.8)/1.7)
    radius=(2.+92.*ease((t-12)/22)) if t>=12 else .005
    strength=(.035+3.32*lit if t>=12 else 0.)*fade
    world_keys(och,f,p);world_keys(lch,f,p)
    for ch in och[6:9]:key(ch,f,radius/50.)
    param('OrbRadiance',f,strength);key(power,f,1500*lit*fade)
cuts=seq.add_track(u.MovieSceneCameraCutTrack)
for i,(beg,end,name) in enumerate(SHOTS):
    a=spawn(u.CineCameraActor,name,folder='Cameras');cc=a.get_cine_camera_component()
    film=cc.filmback;film.sensor_width=36;film.sensor_height=20.25;cc.filmback=film
    focus=cc.focus_settings;focus.focus_method=u.CameraFocusMethod.MANUAL;cc.focus_settings=focus
    _,_,cc.current_focal_length,_,cc.current_aperture=seaside_camera(i,beg/24)
    camera_bind,ch=transform(a,beg,end);cut=cuts.add_section();cut.set_range(beg,end);cut.set_camera_binding_id(seq.get_binding_id(camera_bind))
    cb=seq.add_possessable(cc);cb.set_parent(camera_bind)
    def optical(prop_name,path):
        track=cb.add_track(u.MovieSceneFloatTrack);track.set_property_name_and_path(prop_name,path)
        sec=track.add_section();sec.set_range(beg,end);return sec.get_all_channels()[0]
    focal=optical('CurrentFocalLength','CurrentFocalLength')
    focus_distance=optical('ManualFocusDistance','FocusSettings.ManualFocusDistance')
    aperture=optical('CurrentAperture','CurrentAperture')
    for f in sorted({beg,end,*range(beg,end,2)}):
        t=f/24
        p,target,mm,distance,fstop=seaside_camera(i,t)
        key(focus_distance,f,distance);key(aperture,f,fstop)
        r=u.MathLibrary.find_look_at_rotation(at(p),at(target));world_keys(ch,f,p)
        for j,v in enumerate((r.roll,r.pitch,r.yaw),3):key(ch[j],f,v)
        key(focal,f,mm)
        if i==2:
            if f==beg:
                dome_bind,dome_channels=transform(dome,0,N)
                for scale in dome_channels[6:9]:scale.set_default(7000.)
                world_keys(dome_channels,0,(0,0,0))
            world_keys(dome_channels,f,p if t>=53.5 else (0,0,0))
        if f==beg:a.set_actor_location_and_rotation(at(p),r,False,False)
fade_track=seq.add_track(u.MovieSceneFadeTrack);fade_track.set_display_name('Celestial fade to black')
fade_section=fade_track.add_section();fade_section.set_range(0,N)
fade_channel=fade_section.get_all_channels()[0]
for frame in [0,2004,*range(2007,2107,3),2107,N]:
    key(fade_channel,frame,ease((frame-2004)/103))
seq.delete_marked_frames()
for f,label in [(0,'Foredune'),(162,'Waterline'),(318,'Approach from the front'),(456,'They notice the light'),(714,'The light over their shoulders'),(288,'Light on the sand'),(816,'Ascent complete | hover begins'),(1056,'Launch | strangeWorld enters'),(1212,'Follow the ascent'),(1284,'Orb vanishes | thirty seconds in space'),(2004,'Fade to black')]:
    mark=u.MovieSceneMarkedFrame();mark.frame_number=u.FrameNumber(f);mark.label=label;seq.add_marked_frame(mark)
assert E.save_loaded_asset(seq,False)
sa=spawn(u.LevelSequenceActor,'Beach Night | master sequence',folder='Edit');sa.set_sequence(seq)
play=sa.get_editor_property('playback_settings');play.set_editor_property('auto_play',True);play.set_editor_property('hide_hud',True);play.set_editor_property('hide_player',True);sa.set_editor_property('playback_settings',play)
opening_pos,opening_aim,*_=seaside_camera(0,0.)
u.get_editor_subsystem(u.UnrealEditorSubsystem).set_level_viewport_camera_info(at(opening_pos),u.MathLibrary.find_look_at_rotation(at(opening_pos),at(opening_aim)))
assert levels.save_current_level()
for n,width,step in [('Review',1920,1),('UHD',3840,1),('Proof',1280,72)]:
    name='MRQ_Beach_'+n;path=B+'/Edit/'+name
    cfg=E.load_asset(path) if E.does_asset_exist(path) else tools.create_asset(name,B+'/Edit',u.MoviePipelinePrimaryConfig,u.MoviePipelinePrimaryConfigFactory())
    out=cfg.find_or_add_setting_by_class(u.MoviePipelineOutputSetting);out.output_directory=u.DirectoryPath(str(render/('Frames'+n)));out.output_resolution=u.IntPoint(width,width*9//16);out.file_name_format='{frame_number}';out.zero_pad_frame_numbers=6;out.output_frame_step=step;out.output_frame_rate=u.FrameRate(24,1);out.use_custom_frame_rate=True;out.flush_disk_writes_per_shot=True
    cfg.find_or_add_setting_by_class(u.MoviePipelineDeferredPassBase);cfg.find_or_add_setting_by_class(u.MoviePipelineImageSequenceOutput_JPG)
    aa=cfg.find_or_add_setting_by_class(u.MoviePipelineAntiAliasingSetting);aa.spatial_sample_count=1 if n=='Proof' else 4;aa.temporal_sample_count=1;aa.engine_warm_up_count=8;aa.render_warm_up_count=4
    game=cfg.find_or_add_setting_by_class(u.MoviePipelineGameOverrideSetting);game.cinematic_quality_settings=False;game.use_lod_zero=False
    c=cfg.find_or_add_setting_by_class(u.MoviePipelineConsoleVariableSetting)
    for k,v in {'r.AntiAliasingMethod':2,'r.DynamicGlobalIlluminationMethod':0,'r.ReflectionMethod':0,'r.Shadow.Virtual.Enable':0,'r.ShadowQuality':4,'r.Shadow.MaxResolution':2048,'r.ScreenPercentage':100,'r.VolumetricFog':0,'r.Lumen.DiffuseIndirect.Allow':0,'r.Lumen.Reflections.Allow':0,'r.MotionBlurQuality':3,'r.ContactShadows':1,'r.DepthOfFieldQuality':3,'r.Tonemapper.Sharpen':0,'r.TemporalAASamples':16}.items():c.add_or_update_console_variable(k,float(v))
    E.save_loaded_asset(cfg,False)
print('BEACH_STAGE_READY')
