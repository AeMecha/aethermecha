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
        if 'NightTransit' in map(str,a.tags) or a.get_actor_label()=='Jay / hair under beanie': A.destroy_actor(a)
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
fog=spawn(u.ExponentialHeightFog,'Air between the rail decks',(0,0,-260)).get_component_by_class(u.ExponentialHeightFogComponent)
for k,v in dict(fog_density=.077,fog_height_falloff=.056,start_distance=120.,fog_max_opacity=.94,fog_inscattering_luminance=u.LinearColor(.007,.014,.029,1)).items():fog.set_editor_property(k,v)
fog.set_volumetric_fog(True);fog.set_volumetric_fog_distance(19300.);fog.set_volumetric_fog_extinction_scale(1.29)
post=spawn(u.PostProcessVolume,'Night stock',(0,0,0));post.set_editor_property('unbound',True)
pp=post.get_editor_property('settings')
for k,v in dict(dynamic_global_illumination_method=u.DynamicGlobalIlluminationMethod.LUMEN,reflection_method=u.ReflectionMethod.LUMEN,auto_exposure_min_brightness=0.,auto_exposure_max_brightness=0.,auto_exposure_bias=-1.43,bloom_intensity=.50,bloom_threshold=-.30,vignette_intensity=.29,motion_blur_amount=.28,motion_blur_max=2.7,motion_blur_target_fps=24,film_grain_intensity=.085,depth_of_field_depth_blur_amount=.072,depth_of_field_depth_blur_radius=3.1,lumen_scene_lighting_quality=1.7,lumen_scene_detail=1.6,lumen_final_gather_quality=1.8,lumen_reflection_quality=1.7).items():
    pp.set_editor_property('override_'+k,True);pp.set_editor_property(k,v)
post.set_editor_property('settings',pp);post.add_or_update_blendable(load(B+'/M_NightWardAir'),1.)
sun=spawn(u.DirectionalLight,'Violet return off the cavern',(-600,-800,1800),R(pitch=-38,yaw=42))
sun.light_component.set_intensity(.24);sun.light_component.set_light_color(u.LinearColor(.32,.44,.77,1));sun.light_component.set_cast_shadows(True);sun.light_component.set_volumetric_scattering_intensity(.29)
rng=random.Random(1999);cube='/Engine/BasicShapes/Cube'
# Repeating track actually extends under the train, with piers disappearing into the lower levels.
for i in range(-5,13):
    mesh('Local rail %d'%i,'ElevatedWay',(i*2000,0,0))
    if i%2==0:mesh('Pier %d'%i,cube,(i*2000,0,-3370),(3.8,3.9,64),0,'Concrete')
    mesh('South return rail %d'%i,'ElevatedWay',(i*2000,7550,-1820),(.99,.9,1))
from rail_finish import dress
for i in range(-6,21):
    girder=mesh('Night local / bolted girder %02d'%i,B+'/SM_NightViaduct',(i*1000,0,-11))
    dress(girder,globals(),{'Graphite':'Steel','Oxide':'Steel'})
from ward_power import circuit, connect as connect_ward
for j,(y,bottom,sep) in enumerate([(4400,-4900,1980),(8500,-5850,2400),(12700,-6750,2160),(17900,-6700,2270),(-6500,-5500,2450),(-11200,-6100,2450)]):
    for i in range(-7,13):
        x=i*sep+rng.uniform(-300,300)+(j%2)*770
        kind=rng.randrange(9);sc=rng.uniform(.78,1.18);sz=rng.uniform(.88,1.60) if j<1 else rng.uniform(.97,2.02)
        yy=y+rng.uniform(-420,420);angle=rng.choice([0,0,3,90])
        if j in (0,4):
            height=(.84+.36*rng.random())
            building=mesh('Lower ward / '+str((j,i)),B+'/SM_LowerWard_'+str((i+3*j)%3),(x,yy,bottom+1500+560*math.sin(i*.99)),(sc,sc,height),(-4 if i%3==1 else 4)+(180 if j==4 else 0))
        else:building=mesh('Ward %d / stack %d'%(j,i),'DistrictBlock%02d'%kind,(x,yy,bottom),(sc,sc,sz),angle)
        dress(building,globals(),{'TenementBrick':'Brick','CliffMasonry':'Bedrock'})
        connect_ward(building,circuit(j,i),globals())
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
board=supported('Lock Nine / last carrier','Neon_DisplayCase',6650,1690,455,1.08)
for i,name in enumerate(board.static_mesh_component.get_material_slot_names()):
    if str(name)=='LineDisplay':board.static_mesh_component.set_material(i,load(B+'/M_RCN_Phosphor'))
aux=supported('Thermal exchange feed','Neon_DisplayCase',11880,3780,585,.89)
for i,name in enumerate(aux.static_mesh_component.get_material_slot_names()):
    if str(name)=='LineDisplay':aux.static_mesh_component.set_material(i,load(mats+'HeatDisplay'))
def marquee(label,key,x,y,z,sx,sz):
    a=mesh(label,'Neon_DisplayCase',(x,y,z),(sx,.74,sz))
    c=a.static_mesh_component;c.set_material(c.get_material_index('LineDisplay'),load(B+'/M_Night'+key))
    return a
for label,design,x,y,z,sx,sz in [
    ('Bathhouse / wet blade','Hotel',-650,3380,835,.91,.56),
    ('Coil merchants / night exchange','Exchange',3220,3300,245,.86,.52),
    ('Night ferry / departure side','Ferry',8050,2870,532,1.0,.55),
    ('West bathhouse','Hotel',11980,3050,955,.75,.50)]:
    marquee(label,design,x,y,z,sx,sz)
mx,my,mz=4520,2650,72
mesh('Kiln Motor Works / pedestal',cube,(mx,my,mz-1540),(3.7,4.1,30.8),mat='Concrete')
mesh('Kiln Motor Works / projector','Neon_Projector',(mx,my,mz),(1.6,1.6,1.1))
ad=mesh('Kiln Motor Works / EX-47E dealer projection',B+'/SM_EX47E_DealerPrint',(mx,my,mz+78),(1.70,)*3)
ac=ad.static_mesh_component;ac.set_cast_shadow(False);_,ch=transform(ad)
for f in range(0,N+1,6):
    t=f/24;key(ch[5],f,22.-(t-11.)*(360./23.));key(ch[2],f,mz+78+1.5*math.sin(t*.65))
marquee('Kiln Motor Works / sales and lease','Dealer',mx,my-335,mz-22,.75,.29)
mp=seq.add_track(u.MovieSceneMaterialParameterCollectionTrack);mp.set_editor_property('mpc',load(B+'/MPC_NightBroadcast'));mp.set_display_name('Street display sync');ms=mp.add_section();ms.set_range(0,N)
tick=seq.get_tick_resolution()
for f in (0,N):ms.add_scalar_parameter_key('OnAirSeconds',u.FrameNumber(round(f*tick.numerator/tick.denominator/24)),f/24.,u.MovieSceneKeyInterpolation.LINEAR)
for idx,(x,y,z,color) in enumerate([(2240,2610,510,(.77,.09,.37)),(3480,1590,635,(.08,.67,.94)),(6650,1870,470,(.89,.20,.055)),(9500,2470,800,(.04,.87,.47))]):
    rect('Marquee bounce %d'%idx,(x,y-320,z+210),(x,y+250,z-140),color,920,420,160,2250)
# Layered vapor below the viaduct, with localized scatter near the light sources.
for i,(x,y,z,sx,sy,sz) in enumerate([(550,-1050,85,2430,1100,410),(2750,-970,-45,1480,930,350),(4460,4050,230,2380,1000,460),(6900,3500,440,1500,880,390),(10160,-1150,95,2400,1070,450),(-1450,930,-230,2100,800,290),(1740,1070,-100,1800,750,220),(5720,1070,-195,1900,720,315),(9280,1180,-135,2360,850,340),(-2850,3700,-810,3600,1250,430),(3500,3470,-560,2900,1230,430),(8220,4600,-370,3150,1100,436),(11000,7200,310,2620,1450,640),(-1250,2100,245,2150,940,590),(1700,2600,170,2250,870,470),(4450,3700,630,1900,690,640),(6840,3150,585,1700,710,530),(9520,2900,380,2370,790,610),(10470,-1430,400,1750,830,640),(-2100,5200,1070,4880,1880,1590),(4160,6800,1420,4820,1800,1850),(9990,6450,1530,4600,1900,1870),(4000,-6020,1180,4600,2000,1740)]):
    mist=mesh('Return steam %d'%i,cube,(x,y,z),(sx/50,sy/50,sz/50),mat=B+'/M_LowerLineFog')
    mist.static_mesh_component.set_cast_shadow(False)
for i,(x,y,z,r) in enumerate([(-380,300,10,920),(2140,275,-105,990),(5380,770,-155,1050),(8320,145,65,1050),(10780,480,-100,1030),(280,1920,-110,1160),(3590,2060,70,1010),(6920,2460,-125,1420),(10370,2210,25,1390)]):
    fog_actor=spawn(u.LocalFogVolume,'Mist caught by the signal %d'%i,(x,y,z));fog_actor.set_actor_scale3d(V(r/500,r/500,r/500))
    fog_comp=fog_actor.get_component_by_class(u.LocalFogVolumeComponent)
    for k,val in dict(radial_fog_extinction=.57,height_fog_extinction=.185,height_fog_falloff=20.,fog_phase_g=.22,fog_albedo=u.LinearColor(.46,.61,.72,1.),fog_emissive=u.LinearColor(.0018,.006,.011,1.)).items():fog_comp.set_editor_property(k,val)
for i,(x,y,z) in enumerate([(-4590,5810,-1440),(1600,5940,-1370),(7680,8200,-1670),(12500,6800,-1450)]):
    mesh('Transfer gallery %d'%i,'Skywalk',(x,y,z),(.56,.67,.8),yaw=9+i*4)
# Pools of neon graze masonry and the undersides of the expressways.
for i,(x,y,z,col) in enumerate([(-850,3150,320,(.58,.076,.30)),(1700,3000,-150,(.08,.44,.79)),(4010,3010,450,(.20,.78,.62)),(6240,3120,270,(.79,.20,.13)),(8830,3210,180,(.08,.54,.68)),(11100,3280,465,(.56,.11,.33))]):
    a=rect('Shops / grazing neon %d'%i,(x-360,y,z+580),(x+160,y+1350,z-430),col,620,140,320,2800)
    a.light_component.set_cast_shadows(True);a.light_component.set_volumetric_scattering_intensity(.22)
for i,x in enumerate(range(-1600,13900,1430)):
    col=[(.1,.50,.81),(.71,.12,.30),(1,.42,.12)][i%3]
    rect('Night line / station reflection %d'%i,(x,-580,443),(x+130,0,164),col,80,226,80,1130)
for i,(x,col) in enumerate(((1280,(.22,.56,.69)),(5650,(.75,.28,.07)),(9810,(.10,.36,.64)))):
    lamp=rect('Maintenance trough / damp girder %d'%i,(x,-375,37),(x+260,0,-28),col,95,168,14,880)
    lamp.light_component.set_volumetric_scattering_intensity(.14)
for i,(x,y,z,sz) in enumerate([(-1850,5530,-2770,.94),(11100,5880,-3090,1.13),(7200,15200,-3390,1.4)]):
    mesh('Back pressure manifold %d'%i,'KG_RockPumps',(x,y,z),(sz,)*3)
    rect('High spill / manifold %d'%i,(x-370,y-1220,z+2250),(x,y,z+1200),(.21,.49,.66),1750,680,330,4300)
floor=95
for idx,x in enumerate((0,-955,-1910)):
    car=mesh('Passenger car / lower line' if idx==0 else 'Night local / coach %d'%idx,B+'/SM_NightCar',(x,0,floor));ride(car)
    lamp=car.static_mesh_component.get_material_index('IceLamp');assert lamp>=0
    car.static_mesh_component.set_material(lamp,load(B+'/M_NightSaloonTube'))
    ride(mesh('Night local / fitted metalwork %d'%idx,B+'/SM_NightCarMetalwork',(x,0,floor)))
from night_cab import install as install_driving_cab
install_driving_cab(globals())
counter=mesh('Deadhead passing below','Fleet_Express',(17500,7550,-1807),yaw=180);_,tr=transform(counter)
for f in (0,N):key(tr[0],f,17500-f*16)
# Facing down the car with the observation window on Jay's left.
jay=spawn(u.SkeletalMeshActor,'Jay / observation seat',(-48,84,floor+3),R(yaw=-75))
sk=jay.skeletal_mesh_component;sk.set_skeletal_mesh_asset(load(cast+'/SK_Jay_FlightBomber'));sk.set_forced_lod(1)
anim=load(B+'/A_Jay_NightWindow');sk.set_animation_mode(u.AnimationMode.ANIMATION_SINGLE_NODE);sk.set_animation(anim)
b=ride(jay);ss=b.add_track(u.MovieSceneSkeletalAnimationTrack).add_section();params=ss.params;params.animation=anim;ss.params=params;ss.set_range(0,N)
sys.path.insert(0,str(here.parents[1]/'TheRuby/SensualPrime/Authoring'))
from handoff_cast import groom
fit=u.Transform();fit.scale3d=V(.89,.885,.935);fit.translation=V(0,.1,9.88)
groom(jay,seq,'Jay / hair under beanie',cast+'/GR_Jay_CapTuck',load(cast+'/M_Jay_IndoorFibers'),load(cast+'/Jay_CapTuckMotion_strands_cache'),fit,[(0,N,.78,0)]).get_owner().tags=['NightTransit']
for name in ('JayRef_Hair','JayRef_Lock'):
    i=sk.get_material_index(name)
    if i>=0:sk.set_material(i,load(dream+'/Grooms/CloudWind/M_CloudCardMask'))
from transit_cast import passengers
passengers(globals())
# Light spilling through each compartment peaks alongside the actual blue signs.
from night_optics import blue_at, carriage_power
for row,(label,x,y,z,aim) in enumerate([('Jay',31,62,285,(-44,88,216)),('Neoma',-155,-26,290,(-202,-13,231)),('Rear bench',-246,39,287,(-290,86,210)),('Far bench',246,-32,290,(215,-86,210))]):
    for blue in (False,True):
        pos=(x,y+(76 if blue else -17),z-(37 if blue else 0))
        color=(.040,.32,1.0) if blue else (1.,.67,.285)
        base=(9.5 if blue else 6.4) if row<2 else (5.8 if blue else 4.7)
        a=rect(label+(' / passing sign' if blue else ' / halogen practical'),pos,aim,color,base,77,61,390)
        v=prop(ride(a),a.light_component,'Intensity','Intensity')
        for f in range(0,N+1,4):
            spill=blue_at(dist(f/24)+aim[0])
            key(v,f,base*carriage_power(f/24.,row*.065)*((.026+.974*spill) if blue else (1.-.83*spill)))
# Wide exterior, front three-quarter, window insert, signal, response, departure.
cuts=seq.add_track(u.MovieSceneCameraCutTrack)
shots=[
 (0,63,'01 / wheels above the ward',(2630,-3100,865),(2070,-2290,565),(510,40,210),(560,64,203),32,2.8),
 (63,116,'01b / Azure Gate pressure glass',(2090,-367,258),(1896,-263,246),(1445,3,181),(1431,4,196),46,2.8),
 (116,188,'02 / Jay hears the carriage',(87,99,222),(66,112,222),(-44,91,211),(-43,92,215),45,3.2),
 (188,265,'02b / riders between shifts',(-68,-37,241),(-103,-40,244),(-210,-13,231),(-208,-10,237),43,3.8),
 (265,371,'03 / passing the dealer projection',(-56,610,431),(-18,650,456),(4520,2590,472),(4520,2590,484),29,2.8),
 (371,493,'04 / Night Desk bulletin',(-10,113,238),(15,118,241),(6650,1690,455),(6650,1690,455),43,3.5),
 (493,615,'05 / recognition',(39,125,219),(17,121,218),(-42,93,216),(-43,93,217),48,3.1),
 (615,720,'06 / the city keeps going',(-1250,-1770,1120),(-2960,-4760,1650),(222,224,230),(840,1500,460),32,3.0)]
for lo,hi,name,p0,p1,a0,a1,lens,fstop in shots:
    worldaim=name.startswith(('03','04'));n=hi-lo
    cam=spawn(u.CineCameraActor,name,(dist(lo/24)+p0[0],*p0[1:]),folder='Cameras')
    cc=cam.get_cine_camera_component();fb=cc.filmback;fb.sensor_width=36;fb.sensor_height=20.25;cc.filmback=fb;cc.current_focal_length=lens;cc.current_aperture=fstop
    if name.startswith('04'):
        news_pp=cc.get_editor_property('post_process_settings');news_pp.set_editor_property('override_depth_of_field_depth_blur_radius',True);news_pp.set_editor_property('depth_of_field_depth_blur_radius',1.15);cc.set_editor_property('post_process_settings',news_pp)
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
        if name.startswith('03'):focus=math.dist(p,aim)
        key(fc,f,focus)
    mark=u.MovieSceneMarkedFrame();mark.frame_number=u.FrameNumber(lo);mark.label=name;seq.add_marked_frame(mark)
tr=seq.add_track(u.MovieSceneAudioTrack);tr.set_display_name('X-999 / score');s=tr.add_section();s.set_sound(load(B+'/SW_X999_NightTransit'));s.set_range(0,N)
s=seq.add_track(u.MovieSceneFadeTrack).add_section();s.set_range(0,N);ch=s.get_all_channels()[0]
for f,v in [(0,.84),(4,.65),(12,.19),(21,0),(683,0),(694,.09),(708,.55),(719,1)]:key(ch,f,v)
save(seq)
sa=spawn(u.LevelSequenceActor,'Night transit / preview',(0,0,0));sa.set_sequence(seq)
U.set_level_viewport_camera_info(V(2630,-3100,865),u.MathLibrary.find_look_at_rotation(V(2630,-3100,865),V(510,40,210)));assert L.save_current_level()
for name,step,width,samples in [('Review',40,960,1),('Master',1,1920,8)]:
    cfg=new('MRQ_NightTransit_'+name,u.MoviePipelinePrimaryConfig,u.MoviePipelinePrimaryConfigFactory())
    dest=cfg.find_or_add_setting_by_class(u.MoviePipelineOutputSetting);dest.output_directory=u.DirectoryPath(str(here.parent/'Frames'/name));dest.output_resolution=u.IntPoint(width,width*9//16);dest.file_name_format='{frame_number}';dest.zero_pad_frame_numbers=6;dest.output_frame_step=step;dest.flush_disk_writes_per_shot=True
    cfg.find_or_add_setting_by_class(u.MoviePipelineDeferredPassBase);cfg.find_or_add_setting_by_class(u.MoviePipelineImageSequenceOutput_JPG)
    aa=cfg.find_or_add_setting_by_class(u.MoviePipelineAntiAliasingSetting);aa.temporal_sample_count=samples;aa.spatial_sample_count=1;aa.engine_warm_up_count=24;aa.render_warm_up_count=12
    cv=cfg.find_or_add_setting_by_class(u.MoviePipelineConsoleVariableSetting)
    for k,v in {'r.AntiAliasingMethod':2,'r.DynamicGlobalIlluminationMethod':1,'r.ReflectionMethod':1,'r.Lumen.Reflections.Allow':1,'r.Lumen.Reflections.ScreenTraces':1,'r.DepthOfFieldQuality':3,'r.VolumetricFog':1,'r.VolumetricFog.GridPixelSize':4,'r.VolumetricFog.GridSizeZ':128,'r.Lumen.Reflections.DownsampleFactor':1,'r.Shadow.Virtual.Enable':0,'r.Tonemapper.Sharpen':.10,'r.HairStrands.Visibility.MSAA.MeanSamplePerPixel':.27}.items():cv.add_or_update_console_variable(k,float(v))
    save(cfg)
print('NIGHT TRANSIT READY',len(seq.get_bindings()),len(cuts.get_sections()))

