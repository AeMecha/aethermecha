"""Reflux City / Ruby underworks. Possessed actors and camera cuts at 24 fps."""
import math,json,sys,unreal as u
from pathlib import Path
E=u.EditorAssetLibrary;L=u.get_editor_subsystem(u.LevelEditorSubsystem);A=u.get_editor_subsystem(u.EditorActorSubsystem);tools=u.AssetToolsHelpers.get_asset_tools()
B='/Game/AetherMecha/Cinematics/RefluxCity/SpyderTunnel';V=u.Vector
def load(path):
    ob=E.load_asset(path);assert ob,path;return ob
on_set=globals().get('ON_SET',False)
club='/Game/AetherMecha/Cinematics/RefluxCity/SensualPrime'
mp=club+'/L_TheRuby_SensualPrime' if on_set else B+'/L_Ruby_Underworks'
seqname='LS_Spyder_Underworks_OnSet' if on_set else 'LS_Spyder_Underworks'
tag='SpyderUnderworksOnSet' if on_set else 'SpyderSump'
end=494
if E.does_asset_exist(mp):
    assert L.load_level(mp)
    for a in A.get_all_level_actors():
        if tag in map(str,a.tags):A.destroy_actor(a)
else:assert L.new_level(mp,False)
def spawn(cls,name,p,folder):
    a=A.spawn_actor_from_class(cls,V(*p));a.set_actor_label(name);a.set_folder_path(folder);a.tags=[tag];return a
def mesh(asset,n,loc=(0,0,0)):
    o=spawn(u.StaticMeshActor,n,loc,'Underworks/Set');c=o.static_mesh_component;c.set_mobility(u.ComponentMobility.MOVABLE)
    c.set_static_mesh(load(B+'/Set/'+asset));o.set_actor_enable_collision(False);return o
mesh('SM_RubySump','Cast-iron overflow bore');water=mesh('SM_SumpWater','Flood | rain rings and lamp reflections')
spy=spawn(u.SkeletalMeshActor,'Spyder | nanobot researcher',(0,72,0),'Underworks/Performance')
comp=spy.skeletal_mesh_component;comp.set_mobility(u.ComponentMobility.MOVABLE);comp.set_skeletal_mesh_asset(load('/Game/AetherMecha/Characters/Spyder/SK_Spyder'));comp.set_forced_lod(1)
anim=load(B+'/Performance/A_Spyder_Search');comp.set_animation_mode(u.AnimationMode.ANIMATION_SINGLE_NODE);comp.set_animation(anim)
colony=mesh('SM_NaniteColony','Runaway colony | beneath the flood',(27,556,-63))
# The submerged body never contributes a visible silhouette or a reflected shadow.
colony.set_actor_hidden_in_game(True);colony.static_mesh_component.set_cast_shadow(False)
# Only the eight small caged wall lamps emit light. Their room-side bulbs are point sources.
for i,(sign,y) in enumerate([(-1,-640),(1,-240),(-1,135),(1,500),(-1,865),(1,1245),(-1,1620),(1,2025)]):
    ob=spawn(u.PointLight,'Utility lamp %02d'%(i+1),(sign*191,y,189),'Underworks/Utility lights')
    c=ob.point_light_component;c.set_mobility(u.ComponentMobility.MOVABLE);c.set_editor_property('intensity_units',u.LightUnits.LUMENS)
    c.set_intensity([1250,830,1650,1600,1150,980,1300,960][i]);c.set_light_color(u.LinearColor(1,.035,.013,1));c.set_editor_property('attenuation_radius',735.)
    c.set_editor_property('source_radius',6.5);c.set_volumetric_scattering_intensity(.65);c.set_cast_shadows(True)
fog=spawn(u.ExponentialHeightFog,'Still air over the sump',(0,0,21),'Underworks/Air').component
for k,val in [('enable_volumetric_fog',True),('volumetric_fog_distance',3100.),('fog_density',.030),('fog_height_falloff',.33),('start_distance',22.),('fog_inscattering_luminance',u.LinearColor(0,0,0,1))]:fog.set_editor_property(k,val)
post=spawn(u.PostProcessVolume,'Dark adaptation | red practicals',(0,0,0),'Underworks/Air');post.set_editor_property('unbound',True);pp=post.settings
for k,v in [('auto_exposure_min_brightness',2.20),('auto_exposure_max_brightness',2.20),('auto_exposure_bias',0.),('bloom_intensity',.42),('motion_blur_amount',.14),('vignette_intensity',.29),('dynamic_global_illumination_method',u.DynamicGlobalIlluminationMethod.NONE),('reflection_method',u.ReflectionMethod.SCREEN_SPACE)]:
    pp.set_editor_property('override_'+k,True);pp.set_editor_property(k,v)
post.settings=pp
q=B+'/Edit/'+seqname;seq=load(q) if E.does_asset_exist(q) else tools.create_asset(seqname,B+'/Edit',u.LevelSequence,u.LevelSequenceFactoryNew())
for t in list(seq.get_tracks()):seq.remove_track(t)
for b in list(seq.get_bindings()):b.remove()
seq.delete_marked_frames();seq.set_display_rate(u.FrameRate(24,1));seq.set_playback_start(0);seq.set_playback_end(end);seq.set_work_range_start(0);seq.set_work_range_end(end/24)
def transform(a,start=0,stop=end):
    b=seq.add_possessable(a);s=b.add_track(u.MovieScene3DTransformTrack).add_section();s.set_range(start,stop);ch=s.get_all_channels()
    p=a.get_actor_location();rot=a.get_actor_rotation();sc=a.get_actor_scale3d()
    for c,v in zip(ch,(p.x,p.y,p.z,rot.roll,rot.pitch,rot.yaw,sc.x,sc.y,sc.z)):c.set_default(v)
    return b,ch
def key(ch,f,v):
    ch.add_key(u.FrameNumber(int(f)),float(v),interpolation=u.MovieSceneKeyInterpolation.LINEAR)
def sm(t):t=max(0,min(1,t));return t*t*(3-2*t)
route=json.loads((Path(__file__).resolve().parents[1]/'Source/SearchRoute.json').read_text())
def place(f):return route[min(round(f),len(route)-1)]
b,ch=transform(spy);section=b.add_track(u.MovieSceneSkeletalAnimationTrack).add_section();section.set_range(0,end);p=section.params;p.animation=anim;section.params=p
for f in [*range(0,end,1),end-1]:
    for c,v in zip(ch,place(f)):key(c,f,v)
src=Path(__file__).resolve().parents[1]/'Source'
trace=json.loads((src/'MercuryContacts.json').read_text())
surface=spawn(u.GeometryCacheActor,'Colony | liquid mercury feelers',(0,0,0),'Underworks/Performance')
gc=surface.get_geometry_cache_component();gc.set_mobility(u.ComponentMobility.MOVABLE)
cache=load(B+'/Set/GC_SumpMercury');gc.set_geometry_cache(cache);gc.set_material(0,load(B+'/Set/M_Sump_Quicksilver'))
bind=seq.add_possessable(surface)
section=bind.add_track(u.MovieSceneGeometryCacheTrack).add_section();section.set_range(0,end)
parameters=section.params;parameters.geometry_cache_asset=cache;section.params=parameters
for i in range(3):
    rim=mesh('SM_SumpMeniscus','Water | sensing filament '+str(i+1));_,channels=transform(rim)
    for f in range(end):
        contact=trace[f][i]
        cross=contact['cross']
        scale=0. if cross is None else sm((contact['tip'][2]-11.5)/2.2)*(1.22+.13*math.sin(.11*f+i))
        if cross:
            key(channels[0],f,cross[0]);key(channels[1],f,cross[1])
        key(channels[2],f,11.59);key(channels[6],f,scale);key(channels[7],f,scale);key(channels[8],f,scale)
# Brief expanding rings follow each boot landing. Dip the rim back below the water
# as its crest dies, so there is no hard disappearance or permanent ring.
footfalls=json.loads((src/'SearchFootfalls.json').read_text())
for idx,(moment,ax,ay) in enumerate(footfalls):
    rim=mesh('SM_SumpMeniscus','Wading | heel strike '+str(idx+1),(ax,ay,8.0));_,channels=transform(rim)
    for step,lift,scale in [(-4,9.7,.34),(-1,11.17,.65),(1,11.52,1.02),(5,11.65,1.80),(11,11.56,2.55),(18,11.38,3.04),(26,10.85,3.3)]:
        frame=max(0,moment+step);key(channels[2],frame,lift);key(channels[6],frame,scale*.84);key(channels[7],frame,scale)
# Several pressure-joint droplets visibly fall into their own growing shader rings.
for i,(x,y) in enumerate([(-65,210),(84,338),(-72,600),(42,64),(130,860)]):
    ob=mesh('SM_SumpDrop','Falling water | leak '+str(i+1),(x,y,212));_,c=transform(ob)
    for f in range(end):
        phase=(f/24*.62+i*.37)%1;z=11.6+202*(1-phase**2)
        key(c[2],f,z)
cuts=seq.add_track(u.MovieSceneCameraCutTrack)
shots=[(0,70,'Along the flood',30),(70,158,'Hands in the coat',40),(158,194,'In the current',34),(194,355,'Skittle bugs',58),(355,404,'Under the reflection',46),(404,433,'Looking away',63),(433,470,'Contact on the east main',55),(470,494,'Across the bore',72)]
for lo,hi,name,lens in shots:
    cam=spawn(u.CineCameraActor,name,(0,0,0),'Underworks/Cameras')
    cc=cam.get_cine_camera_component();film=cc.filmback;film.sensor_width=36;film.sensor_height=20.25;cc.filmback=film;cc.current_focal_length=lens;cc.current_aperture={0:5.6,70:4.5,158:4.5,194:3.5,355:3.8,404:3.5,433:3.2,470:3.0}[lo]
    fs=cc.focus_settings;fs.focus_method=u.CameraFocusMethod.MANUAL;fs.manual_focus_distance=225.;cc.focus_settings=fs
    binding,tracks=transform(cam,lo,hi);cut=cuts.add_section();cut.set_range(lo,hi);cut.set_camera_binding_id(seq.get_binding_id(binding))
    cb=seq.add_possessable(cc);cb.set_parent(binding);ft=cb.add_track(u.MovieSceneFloatTrack);ft.set_property_name_and_path('ManualFocusDistance','FocusSettings.ManualFocusDistance')
    sec=ft.add_section();sec.set_range(lo,hi);fch=sec.get_all_channels()[0];prev=None
    for f in sorted(set([*range(lo,hi,3),hi-1])):
        u0=sm((f-lo)/max(1,hi-lo-1));sx,sy,_=place(f)
        focus=None
        if lo==0:
            eye=(-168+14*u0,-371+24*u0,65+4*u0);target=(sx+16,sy+50,94+3*u0)
        elif lo==70:
            # Frame the pocket mouths and his brow together; a shallow arc across the lamp.
            eye=(128-24*u0,452+5*u0,119+10*u0);target=(sx-4,sy+1,122+4*u0)
        elif lo==158:
            eye=(-84+14*u0,sy+258-13*u0,24+5*u0);target=(sx+9,sy+8,120)
        elif lo==194:
            eye=(-74+44*u0,sy+198-32*u0,150+7*u0);target=(sx+3,sy,146+4*u0)
        elif lo==355:
            # Find the ripple over the shoulder and pull focus off the sleeve onto it.
            eye=(sx+42+21*u0,sy-91+12*u0,147-21*u0);target=(22+8*u0,549+5*u0,28-7*u0)
            focus=155+(math.dist(eye,target)-155)*sm((f-357)/26)
        elif lo==404:
            eye=(-51+8*u0,sy+163-11*u0,157);target=(sx+2,sy,152+u0)
        elif lo==433:
            eye=(103+13*u0,653-16*u0,44+5*u0);target=(186+12*u0,550,45+4*u0)
            focus=math.dist(eye,(207.60,551,55)) + 17*(1-sm((f-433)/16))
        else:
            eye=(19+7*u0,sy+167-21*u0,156+u0);target=(sx+5+4*u0,sy+3,150+2*u0)
        ep=V(*eye);tp=V(*target);rr=u.MathLibrary.find_look_at_rotation(ep,tp)
        yaw=rr.yaw if prev is None else prev+math.remainder(rr.yaw-prev,360);prev=yaw
        for c,v in zip(tracks,(*eye,0.,rr.pitch,yaw)):key(c,f,v)
        key(fch,f,(tp-ep).length() if focus is None else focus)
        if f==lo:cam.set_actor_location(ep,False,False);cam.set_actor_rotation(rr,False)
    marker=u.MovieSceneMarkedFrame();marker.frame_number=u.FrameNumber(lo);marker.label=name;seq.add_marked_frame(marker)
for name in (('Underworks_Ambience','Sump_DialoguePerspective','Ruby_Through_Concrete') if on_set else ('Underworks_Ambience','Sump_DialoguePerspective')):
    tr=seq.add_track(u.MovieSceneAudioTrack);tr.set_display_name('Abandoned tunnel | field recording' if name=='Underworks_Ambience' else 'Spyder | recorded dialogue' if name=='Sump_DialoguePerspective' else 'The Ruby through the ceiling')
    s=tr.add_section();s.set_sound(load(B+'/Audio/SW_'+name));s.set_range(0,end)
tr=seq.add_track(u.MovieSceneAudioTrack);tr.set_display_name('East main | single pipe tick')
tap=tr.add_section();tap.set_sound(load(B+'/Audio/SW_Sump_PipeTick'));tap.set_range(452,475)
marker=u.MovieSceneMarkedFrame();marker.frame_number=u.FrameNumber(452);marker.label='Feeler touches east main';seq.add_marked_frame(marker)
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sump_groom import fit
fit(spy,seq,tag)
from hunt_stage import extend
extend(globals())
if on_set:
    # Parent every relative transform before moving the whole set out of the club.
    # Sequencer keys stay in the same tunnel coordinates in both worlds.
    localactors=[ob for ob in A.get_all_level_actors() if tag in map(str,ob.tags)]
    anchor=spawn(u.TargetPoint,'Ruby underworks | set origin',(0,0,0),'Underworks/Set')
    anchor.root_component.set_mobility(u.ComponentMobility.MOVABLE)
    rule=u.AttachmentRule.KEEP_WORLD
    for ob in localactors:
        if isinstance(ob,(u.PostProcessVolume,u.ExponentialHeightFog)) or ob.get_attach_parent_actor():continue
        ob.root_component.set_mobility(u.ComponentMobility.MOVABLE)
        ob.attach_to_actor(anchor,'',rule,rule,rule,False)
    anchor.set_actor_location(V(40000,0,0),False,False)
    post.set_editor_property('enabled',False)
    fog.set_visibility(False)
else:
    player=spawn(u.LevelSequenceActor,'Spyder | Play the underworks',(0,0,0),'Underworks/Edit');player.set_sequence(seq);settings=player.playback_settings;settings.auto_play=True;settings.hide_player=True;settings.hide_hud=True;player.set_editor_property('playback_settings',settings)
    spawn(u.PlayerStart,'Access landing',(173,0,100),'Underworks/Edit')
assert E.save_loaded_asset(seq,False);assert L.save_current_level()
preset=B+'/Edit/MRQ_Underworks1080'
cfg=load(preset) if E.does_asset_exist(preset) else E.duplicate_asset('/Game/AetherMecha/Cinematics/RefluxCity/SensualPrime/Edit/MRQ_SensualPrime1080',preset)
out=cfg.find_or_add_setting_by_class(u.MoviePipelineOutputSetting);out.output_directory=u.DirectoryPath('/mnt/MECHA/AetherMecha/Renders/RefluxCity/TheRuby/SensualPrime/UnderworksFrames')
assert E.save_loaded_asset(cfg,False)
from border_stage import install as install_border
install_border(on_set)
print('EX47 SUCCESS')

