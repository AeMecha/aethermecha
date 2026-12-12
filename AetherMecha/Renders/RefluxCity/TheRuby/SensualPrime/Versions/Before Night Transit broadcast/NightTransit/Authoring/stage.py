"""The night local after Lock Nine. World positions and focus pulls are in cm."""
import sys,os,math,random
from pathlib import Path
import unreal as u
here=Path(__file__).resolve().parent;sys.path.insert(0,str(here))
from assets import B,dream,cast,E,tools,load,new,save,build
if not os.getenv('TRANSIT_LAYOUT_ONLY'):build()
A=u.get_editor_subsystem(u.EditorActorSubsystem);L=u.get_editor_subsystem(u.LevelEditorSubsystem)
U=u.get_editor_subsystem(u.UnrealEditorSubsystem);V=u.Vector;R=u.Rotator
N=720;rate=u.FrameRate(24,1);district=dream+'/District/SM_';mats=dream+'/Materials/M_'
mapname=B+'/L_NightTransit'
if E.does_asset_exist(mapname):
    assert L.load_level(mapname)
    for a in A.get_all_level_actors():
        if 'NightTransit' in map(str,a.tags): A.destroy_actor(a)
else:assert L.new_level(mapname,False)
seq=new('LS_Jay_NightTransit',u.LevelSequence,u.LevelSequenceFactoryNew())
for b in list(seq.get_bindings()):b.remove()
for tr in list(seq.get_tracks()):seq.remove_track(tr)
seq.delete_marked_frames();seq.set_display_rate(rate);seq.set_playback_start(0);seq.set_playback_end(N)
def spawn(cls,label,p,rot=None,folder='Night local'):
    a=A.spawn_actor_from_class(cls,V(*p),rot or R());a.set_actor_label(label);a.tags=['NightTransit'];a.set_folder_path(folder);return a
def mesh(n,which,p,scale=(1,1,1),yaw=0,mat=None,folder='District'):
    a=spawn(u.StaticMeshActor,n,p,R(yaw=yaw),folder);c=a.static_mesh_component;c.set_mobility(u.ComponentMobility.MOVABLE)
    c.set_static_mesh(load(which if which.startswith('/') else district+which));a.set_actor_scale3d(V(*scale));a.set_actor_enable_collision(False)
    if mat:c.set_material(0,load(mat if mat.startswith('/') else mats+mat))
    return a
def rect(n,p,aim,col,intensity,width,height,radius,folder='Practical light'):
    a=spawn(u.RectLight,n,p,u.MathLibrary.find_look_at_rotation(V(*p),V(*aim)),folder)
    c=a.light_component;c.set_mobility(u.ComponentMobility.MOVABLE);c.set_intensity(intensity);c.set_light_color(u.LinearColor(*col,1))
    c.set_editor_property('attenuation_radius',radius);c.set_editor_property('source_width',width);c.set_editor_property('source_height',height)
    c.set_cast_shadows(False);c.set_volumetric_scattering_intensity(.075);return a
def transform(a,lo=0,hi=N):
    b=seq.add_possessable(a);s=b.add_track(u.MovieScene3DTransformTrack).add_section();s.set_range(lo,hi)
    ch=s.get_all_channels();r=a.get_actor_rotation()
    for c,v in zip(ch,[*a.get_actor_location().to_tuple(),r.roll,r.pitch,r.yaw,*a.get_actor_scale3d().to_tuple()]):c.set_default(v)
    return b,ch
def key(c,f,v):c.add_key(u.FrameNumber(int(f)),float(v),interpolation=u.MovieSceneKeyInterpolation.LINEAR)
def dist(t):return 340*t+37*math.sin(.13*t)
def railz(t):return .32*math.sin(3.57*t)+.15*math.sin(7.14*t+.63)
def ride(a):
    p=a.get_actor_location();b,ch=transform(a)
    for f in range(0,N+1,4):
        t=f/24;key(ch[0],f,p.x+dist(t));key(ch[2],f,p.z+railz(t))
    return b
def prop(b,comp,name,path):
    cb=seq.add_possessable(comp);cb.set_parent(b);tr=cb.add_track(u.MovieSceneFloatTrack)
    tr.set_property_name_and_path(name,path);s=tr.add_section();s.set_range(0,N);return s.get_all_channels()[0]
fog=spawn(u.ExponentialHeightFog,'Air between the rail decks',(0,0,-1200)).get_component_by_class(u.ExponentialHeightFogComponent)
for k,v in dict(fog_density=.027,fog_height_falloff=.095,start_distance=180.,fog_max_opacity=.87,fog_inscattering_luminance=u.LinearColor(.012,.022,.046,1)).items():fog.set_editor_property(k,v)
fog.set_volumetric_fog(True);fog.set_volumetric_fog_distance(16200.);fog.set_volumetric_fog_extinction_scale(.63)
post=spawn(u.PostProcessVolume,'Night stock',(0,0,0));post.set_editor_property('unbound',True)
pp=post.get_editor_property('settings')
for k,v in dict(dynamic_global_illumination_method=u.DynamicGlobalIlluminationMethod.NONE,reflection_method=u.ReflectionMethod.SCREEN_SPACE,auto_exposure_min_brightness=0.,auto_exposure_max_brightness=0.,auto_exposure_bias=-.78,bloom_intensity=.37,vignette_intensity=.24,motion_blur_amount=.17,motion_blur_max=2.1,motion_blur_target_fps=24,film_grain_intensity=.085).items():
    pp.set_editor_property('override_'+k,True);pp.set_editor_property(k,v)
post.set_editor_property('settings',pp)
sun=spawn(u.DirectionalLight,'Violet return off the cavern',(-600,-800,1800),R(pitch=-38,yaw=42))
sun.light_component.set_intensity(.41);sun.light_component.set_light_color(u.LinearColor(.32,.44,.77,1));sun.light_component.set_cast_shadows(True);sun.light_component.set_volumetric_scattering_intensity(.29)
rng=random.Random(1999);cube='/Engine/BasicShapes/Cube'
# Repeating track actually extends under the train, with piers disappearing into the lower levels.
for i in range(-5,13):
    mesh('Local rail %d'%i,'ElevatedWay',(i*2000,0,0))
    if i%2==0:mesh('Pier %d'%i,cube,(i*2000,0,-3370),(3.8,3.9,64),0,'Concrete')
    mesh('South return rail %d'%i,'ElevatedWay',(i*2000,7550,-1820),(.99,.9,1))
for j,(y,bottom,sep) in enumerate([(4400,-4900,1980),(8500,-5850,2400),(12700,-6750,2160),(17900,-6700,2270),(-6500,-5500,2450),(-11200,-6100,2450)]):
    for i in range(-7,13):
        x=i*sep+rng.uniform(-300,300)+(j%2)*770
        kind=rng.randrange(9);sc=rng.uniform(.78,1.18);sz=rng.uniform(.88,1.60) if j<1 else rng.uniform(.97,2.02)
        mesh('Ward %d / stack %d'%(j,i),'DistrictBlock%02d'%kind,(x,y+rng.uniform(-420,420),bottom),(sc,sc,sz),rng.choice([0,0,3,90]))
for kind,x,y,z,scale in [('KG_TerracedHomes',3400,7850,-3900,1.35),('Retorts',10300,10050,-5360,1.56),('KG_LanternTenements',-3100,7210,-6180,1.),('SawtoothKilns',7600,11400,-5050,1.6)]:
    mesh(kind,kind,(x,y,z),(scale,)*3)
mesh('The overhead fault','HangingCathedrals',(0,0,2300),(1.1,1.1,1.))
for i in range(-3,9):
    x=i*1970+370
    # Railside maintenance stanchions convey speed in short foreground wipes.
    mesh('Signal support %d'%i,cube,(x,415,-330),(.27,.35,18.8),mat='Iron')
    mesh('Bracket %d'%i,cube,(x,413,545),(.63,.67,.43),mat='RailRoof')
    mesh('Service beacon %d'%i,cube,(x,377,545),(.41,.055,.13),mat='Ice' if i%4 else 'Signal')
def supported(n,kind,x,y,z,sc):
    a=mesh(n,kind,(x,y,z),(sc,sc,sc))
    for side in (-1,1):
        px=x+side*325*sc
        mesh(n+' / strut',cube,(px,y+72,z-1490),(.20,.27,29.8),mat='RailOxide')
        mesh(n+' / lateral',cube,(px,y+218,z-50),(.15,4.2,.19),mat='Iron')
    return a
supported('Azure Gate / glazed enamel',dream+'/AzureGate/Signs/SM_Neon_AzureGate',-305,2550,548,.89)
supported('Night Market / vacant gallery','Neon_NightMarket',2240,2610,516,.83)
supported('Relay section / green blade','Neon_Relay',9500,2470,800,.95)
board=supported('Lock Nine / last carrier','Neon_DisplayCase',6650,1870,470,.82)
for i,name in enumerate(board.static_mesh_component.get_material_slot_names()):
    if str(name)=='LineDisplay':board.static_mesh_component.set_material(i,load(B+'/M_NoSignal'))
aux=supported('Thermal exchange feed','Neon_DisplayCase',11880,3780,585,.89)
for i,name in enumerate(aux.static_mesh_component.get_material_slot_names()):
    if str(name)=='LineDisplay':aux.static_mesh_component.set_material(i,load(mats+'HeatDisplay'))
for x,y,z,sz in [(3480,1590,128,1.0),(9800,3600,182,1.35)]:
    mesh('Projector pedestal',cube,(x,y,z-1420),(3.4,3.8,28),mat='Concrete')
    mesh('Optical lens','Neon_Projector',(x,y,z),(sz,)*3)
    mesh('Phosphor scatter','Neon_Cone',(x,y,z+80*sz),(.64*sz,.64*sz,3.2*sz))
    orb=mesh('Suspended transit orrery','Neon_LineOrrery',(x,y,z+510*sz),(sz,)*3)
    _,ch=transform(orb)
    for f in range(0,N+1,8):
        t=f/24;key(ch[5],f,32+3*t);key(ch[4],f,10+7*math.sin(.28*t));key(ch[2],f,z+510*sz+8*math.sin(.64*t))
for idx,(x,y,z,color) in enumerate([(2240,2610,510,(.77,.09,.37)),(3480,1590,635,(.08,.67,.94)),(6650,1870,470,(.89,.20,.055)),(9500,2470,800,(.04,.87,.47))]):
    rect('Marquee bounce %d'%idx,(x,y-320,z+210),(x,y+250,z-140),color,530,420,160,1650)
# Layered vapor below the viaduct, with localized scatter near the light sources.
for i,(x,y,z,sx,sy,sz) in enumerate([(-2850,3700,-810,3600,1250,430),(3500,3470,-560,2900,1230,430),(8220,4600,-370,3150,1100,436),(11000,7200,310,2620,1450,640)]):
    mist=mesh('Return steam %d'%i,cube,(x,y,z),(sx/50,sy/50,sz/50),mat='CavernMist')
    mist.static_mesh_component.set_cast_shadow(False)
for i,(x,y,z,r) in enumerate([(280,1920,-110,1160),(3590,2060,70,1010),(6920,2460,-125,1420),(10370,2210,25,1390)]):
    fog_actor=spawn(u.LocalFogVolume,'Mist caught by the signal %d'%i,(x,y,z));fog_actor.set_actor_scale3d(V(r/500,r/500,r/500))
    fog_comp=fog_actor.get_component_by_class(u.LocalFogVolumeComponent)
    for k,val in dict(radial_fog_extinction=.42,height_fog_extinction=.13,height_fog_falloff=20.,fog_phase_g=.22,fog_albedo=u.LinearColor(.46,.61,.72,1.),fog_emissive=u.LinearColor(.0018,.006,.011,1.)).items():fog_comp.set_editor_property(k,val)
for i,(x,y,z) in enumerate([(-4590,5810,-1440),(1600,5940,-1370),(7680,8200,-1670),(12500,6800,-1450)]):
    mesh('Transfer gallery %d'%i,'Skywalk',(x,y,z),(.56,.67,.8),yaw=9+i*4)
# A winged projection from the old exchange is still going through its idle cycle.
birdx,birdy,birdz=4760,1810,465
mesh('Exchange lamp / foundation',cube,(birdx,birdy,birdz-2450),(3.5,3.1,42),mat='Concrete')
mesh('Exchange lamp / emitter','Neon_Projector',(birdx,birdy,birdz-360),(.94,)*3)
mesh('Exchange lamp / air column','Neon_Cone',(birdx,birdy,birdz-283),(.61,.61,3.0))
bird={}
for part in ('Body','Near','Far'):
    bird[part]=transform(mesh('Canary exchange / '+part,'Neon_Canary'+part,(birdx,birdy,birdz),(.64,)*3))[1]
for f in range(0,N+1,3):
    t=f/24;phase=2.12*t+.15*math.sin(.57*t);yaw=-9+5.4*math.sin(.28*t);pitch=3*math.cos(t*.4);roll=3.2*math.sin(t*.45)
    pos=V(birdx+20*math.sin(.5*t),birdy+19*math.sin(.4*t),birdz+9*math.cos(.5*t))
    q=u.Rotator(roll=roll,pitch=pitch,yaw=yaw).quaternion()
    for part,side in [('Body',0),('Near',-1),('Far',1)]:
        pivot=pos+q.rotate_vector(V(18*.64,side*56*.64,30*.64)) if side else pos
        for channel,val in zip(bird[part],(*pivot.to_tuple(),roll-side*(20+25*math.sin(phase)),pitch,yaw)):key(channel,f,val)
for i,(x,y,z,sz) in enumerate([(-1850,5530,-2770,.94),(11100,5880,-3090,1.13),(7200,15200,-3390,1.4)]):
    mesh('Back pressure manifold %d'%i,'KG_RockPumps',(x,y,z),(sz,)*3)
    rect('High spill / manifold %d'%i,(x-370,y-1220,z+2250),(x,y,z+1200),(.21,.49,.66),1750,680,330,4300)
floor=95
car=mesh('Passenger car / lower line',B+'/SM_NightCar',(0,0,floor));ride(car)
for i,(kind,x) in enumerate([('Fleet_Branch',893),('Fleet_BranchCoach',-858),('Fleet_BranchTail',-1675)]):
    a=mesh('Azure local / unit %d'%i,kind,(x,0,4),(1.,1.2,1.12));ride(a)
counter=mesh('Deadhead passing below','Fleet_Express',(17500,7550,-1807),yaw=180);_,tr=transform(counter)
for f in (0,N):key(tr[0],f,17500-f*16)
# Facing down the car with the observation window on Jay's left.
jay=spawn(u.SkeletalMeshActor,'Jay / last passenger',(-48,84,floor+3),R(yaw=-75))
sk=jay.skeletal_mesh_component;sk.set_skeletal_mesh_asset(load(cast+'/SK_Jay_FlightBomber'));sk.set_forced_lod(1)
anim=load(B+'/A_Jay_NightWindow');sk.set_animation_mode(u.AnimationMode.ANIMATION_SINGLE_NODE);sk.set_animation(anim)
b=ride(jay);ss=b.add_track(u.MovieSceneSkeletalAnimationTrack).add_section();params=ss.params;params.animation=anim;ss.params=params;ss.set_range(0,N)
sys.path.insert(0,str(here.parents[1]/'TheRuby/SensualPrime/Authoring'))
from handoff_cast import groom
fit=u.Transform();fit.scale3d=V(.89,.885,.935);fit.translation=V(0,.1,9.88)
groom(jay,seq,'Jay / hair under beanie',cast+'/GR_Jay_CapTuck',load(cast+'/M_Jay_IndoorFibers'),load(cast+'/Jay_CapTuckMotion_strands_cache'),fit,[(0,N,.78,0)])
for name in ('JayRef_Hair','JayRef_Lock'):
    i=sk.get_material_index(name)
    if i>=0:sk.set_material(i,load(dream+'/Grooms/CloudWind/M_CloudCardMask'))
# The cabin receives light through moving windows; the fill tracks the bench.
for n,p,col,base,spread,peaks in [
 ('Window blue', (12,122,261),(.22,.56,1),17,70,[(4.2,1.2,20),(10,1.8,27),(15.6,1.7,15),(22.4,2.,20),(27.1,1.6,27)]),
 ('Copper from the next bay',(76,-33,232),(1,.53,.28),9,52,[(1.7,1.1,10),(6.8,1.4,17),(17.9,1.2,13),(21.75,1.,22)]),
 ('Violet trim',(-118,114,247),(.63,.24,.84),10,42,[(6.1,1.6,23),(20.3,1.4,14)])]:
    a=rect(n,p,(-40,88,214),col,base*.14,spread,77,390);b=ride(a);v=prop(b,a.light_component,'Intensity','Intensity')
    for f in range(0,N+1,4):
        t=f/24;key(v,f,(base+sum(amp*math.exp(-((t-at)/w)**2) for at,w,amp in peaks))*(.15 if n!='Violet trim' else .085))
ride(rect('Vacant aisle warm practical',(-15,0,335),(-15,0,100),(1,.59,.31),3.5,145,64,480))
# Wide exterior, front three-quarter, window insert, signal, response, departure.
cuts=seq.add_track(u.MovieSceneCameraCutTrack)
shots=[
 (0,116,'01 / wheels above the ward',(-1040,-1670,585),(-790,-1070,400),(125,118,220),(28,108,216),39,6.3),
 (116,258,'02 / Jay hears the carriage',(87,99,222),(66,112,222),(-44,91,211),(-43,92,215),45,3.2),
 (258,385,'03 / looking past his shoulder',(-118,-25,221),(-99,-4,222),(14,368,260),(144,542,274),34,5.6),
 (385,481,'04 / unanswered station',(-10,113,238),(15,118,241),(6650,1870,470),(6650,1870,470),41,5.6),
 (481,615,'05 / recognition',(39,125,219),(24,124,218),(-42,93,216),(-43,93,217),48,3.4),
 (615,720,'06 / the city keeps going',(-1250,-1770,1120),(-2960,-4760,1650),(222,224,230),(840,1500,460),32,8.)]
for lo,hi,name,p0,p1,a0,a1,lens,fstop in shots:
    worldaim=name.startswith('04');n=hi-lo
    cam=spawn(u.CineCameraActor,name,(dist(lo/24)+p0[0],*p0[1:]),folder='Cameras')
    cc=cam.get_cine_camera_component();fb=cc.filmback;fb.sensor_width=36;fb.sensor_height=20.25;cc.filmback=fb;cc.current_focal_length=lens;cc.current_aperture=fstop
    fs=cc.focus_settings;fs.focus_method=u.CameraFocusMethod.MANUAL;fs.manual_focus_distance=150;cc.focus_settings=fs
    b,ch=transform(cam,lo,hi);s=cuts.add_section();s.set_range(lo,hi);s.set_camera_binding_id(seq.get_binding_id(b))
    fc=prop(b,cc,'ManualFocusDistance','FocusSettings.ManualFocusDistance')
    for f in sorted({*range(lo,hi,3),hi}):
        t=f/24;q=(f-lo)/n;e=q*q*(3-2*q)
        p=[a+(b-a)*e for a,b in zip(p0,p1)];aim=[a+(b-a)*e for a,b in zip(a0,a1)]
        p[0]+=dist(t);p[2]+=railz(t)*.76
        if not worldaim:aim[0]+=dist(t)
        rot=u.MathLibrary.find_look_at_rotation(V(*p),V(*aim))
        for channel,val in zip(ch,(*p,0,rot.pitch,rot.yaw)):key(channel,f,val)
        focus=math.dist(p,aim)
        if name.startswith('03'):focus=240+(1790-240)*e
        key(fc,f,focus)
    mark=u.MovieSceneMarkedFrame();mark.frame_number=u.FrameNumber(lo);mark.label=name;seq.add_marked_frame(mark)
tr=seq.add_track(u.MovieSceneAudioTrack);tr.set_display_name('X-999 / score');s=tr.add_section();s.set_sound(load(B+'/SW_X999_NightTransit'));s.set_range(0,N)
s=seq.add_track(u.MovieSceneFadeTrack).add_section();s.set_range(0,N);ch=s.get_all_channels()[0]
for f,v in [(0,.84),(4,.65),(12,.19),(21,0),(683,0),(694,.09),(708,.55),(719,1)]:key(ch,f,v)
save(seq)
sa=spawn(u.LevelSequenceActor,'Night transit / preview',(0,0,0));sa.set_sequence(seq)
U.set_level_viewport_camera_info(V(-1040,-1670,585),u.MathLibrary.find_look_at_rotation(V(-1040,-1670,585),V(125,118,220)));assert L.save_current_level()
for name,step,width,samples in [('Review',40,960,1),('Master',1,1920,3)]:
    cfg=new('MRQ_NightTransit_'+name,u.MoviePipelinePrimaryConfig,u.MoviePipelinePrimaryConfigFactory())
    dest=cfg.find_or_add_setting_by_class(u.MoviePipelineOutputSetting);dest.output_directory=u.DirectoryPath(str(here.parent/'Frames'/name));dest.output_resolution=u.IntPoint(width,width*9//16);dest.file_name_format='{frame_number}';dest.zero_pad_frame_numbers=6;dest.output_frame_step=step;dest.flush_disk_writes_per_shot=True
    cfg.find_or_add_setting_by_class(u.MoviePipelineDeferredPassBase);cfg.find_or_add_setting_by_class(u.MoviePipelineImageSequenceOutput_JPG)
    aa=cfg.find_or_add_setting_by_class(u.MoviePipelineAntiAliasingSetting);aa.temporal_sample_count=samples;aa.spatial_sample_count=1;aa.engine_warm_up_count=16;aa.render_warm_up_count=8
    cv=cfg.find_or_add_setting_by_class(u.MoviePipelineConsoleVariableSetting)
    for k,v in {'r.AntiAliasingMethod':2,'r.DynamicGlobalIlluminationMethod':0,'r.ReflectionMethod':2,'r.DepthOfFieldQuality':3,'r.VolumetricFog':1,'r.VolumetricFog.GridPixelSize':8,'r.VolumetricFog.GridSizeZ':80,'r.Shadow.Virtual.Enable':0,'r.Tonemapper.Sharpen':.20,'r.HairStrands.Visibility.MSAA.MeanSamplePerPixel':.27}.items():cv.add_or_update_console_variable(k,float(v))
    save(cfg)
print('NIGHT TRANSIT READY',len(seq.get_bindings()),len(cuts.get_sections()))

