"""Stage the order in the established bar. The parent concert runs on its original clock."""
from pathlib import Path
import json,math,os,unreal as u
S=Path(__file__).resolve().parents[1]/'Source'
E=u.EditorAssetLibrary;T=u.AssetToolsHelpers.get_asset_tools();L=u.get_editor_subsystem(u.LevelEditorSubsystem);A=u.get_editor_subsystem(u.EditorActorSubsystem)
C='/Game/AetherMecha/Cinematics/RefluxCity/SensualPrime';B=C.rsplit('/',1)[0]+'/RyderBar'
def load(path):
    asset=E.load_asset(path);assert asset,path;return asset
def save(o):assert E.save_loaded_asset(o,False)
assert L.load_level(C+'/L_TheRuby_SensualPrime');base=load(C+'/Edit/LS_SensualPrime')
import sys
sys.path.insert(0,str(S.parent/'Authoring'))
from bar_timing import FIRST,LENGTH,RYDER,KIKI,ICE,POUR,GLIDE,DUCK,VOICE_TRIM,action_frame,display_frame,groom_sections
mark='RyderBarOrder';label='Azure Cloud | ';first=FIRST;end=LENGTH
for o in A.get_all_level_actors():
    if mark in map(str,o.tags):A.destroy_actor(o)
for b in list(base.get_bindings()):
    if str(b.get_display_name()).startswith(label):b.remove()
for tr in list(base.get_tracks()):
    if str(tr.get_display_name())=='Ryder orders at the rail':base.remove_track(tr)
q=B+'/Edit/LS_Ryder_AzureCloud'
seq=load(q) if E.does_asset_exist(q) else T.create_asset('LS_Ryder_AzureCloud',B+'/Edit',u.LevelSequence,u.LevelSequenceFactoryNew())
for tr in list(seq.get_tracks()):seq.remove_track(tr)
for b in list(seq.get_bindings()):b.remove()
seq.set_display_rate(u.FrameRate(24,1));seq.set_playback_start(0);seq.set_playback_end(end);seq.set_work_range_start(0);seq.set_work_range_end(end/24)
def spawn(cl,n,loc):
    a=A.spawn_actor_from_class(cl,u.Vector(*loc));a.set_actor_label(label+n);a.set_folder_path('Sensual Prime/Azure Cloud');a.tags=[mark];return a
binds={}
def bind(o):
    if o not in binds:binds[o]=seq.add_possessable(o)
    return binds[o]
def sec(t,lo=0,hi=end):
    s=t.add_section();s.set_range(lo,hi);return s
def clear_previous(ch,frames):
    for k in list(ch.get_keys()):
        if k.get_time().frame_number.value in frames:ch.remove_key(k)
def key(ch,f,v):ch.add_key(u.FrameNumber(int(f)),float(v),interpolation=u.MovieSceneKeyInterpolation.LINEAR)
def track(o):return sec(bind(o).add_track(u.MovieScene3DTransformTrack)).get_all_channels()
def visible(o):
    o.set_actor_hidden_in_game(True);s=sec(bind(o).add_track(u.MovieSceneVisibilityTrack));s.get_all_channels()[0].set_default(True)
def floating(comp,owner,prop,path,points):
    bb=bind(comp);bb.set_parent(bind(owner));t=bb.add_track(u.MovieSceneFloatTrack);t.set_property_name_and_path(prop,path);ch=sec(t).get_all_channels()[0]
    for f,v in points:key(ch,f,v)
xr=3910.
def loc(v):return (xr+v[0],v[1],v[2])
actors={}
for role,mesh,position in [('Ryder','/Game/AetherMecha/Characters/Ryder/SK_Ryder',(0,969,0)),('Bartender','/Game/AetherMecha/Characters/KiKi/SK_KiKi',(-8,1183,8.5))]:
    o=spawn(u.SkeletalMeshActor,role,loc(position));c=o.skeletal_mesh_component;c.set_skeletal_mesh_asset(load(mesh));c.set_mobility(u.ComponentMobility.MOVABLE);c.set_forced_lod(1)
    if role=='Bartender':o.set_actor_label(label+'KiKi')
    anim=load(B+'/Performance/A_'+role+'_AzureCloud');c.set_animation_mode(u.AnimationMode.ANIMATION_SINGLE_NODE);c.set_animation(anim)
    s=sec(bind(o).add_track(u.MovieSceneSkeletalAnimationTrack));p=s.params;p.animation=anim;s.params=p;visible(o);actors[role]=o
# The shop step raises the service position. Her palms remain in glass coordinates.
step=spawn(u.StaticMeshActor,'Service step',loc((-8,1190,4.25)));step.static_mesh_component.set_mobility(u.ComponentMobility.MOVABLE);step.static_mesh_component.set_static_mesh(load('/Engine/BasicShapes/Cube'));step.set_actor_scale3d(u.Vector(.94,.72,.085))
step.static_mesh_component.set_material(0,load('/Game/AetherMecha/Materials/TheRuby/Unit04/MI_Unit04_BlackMetal'));visible(step)
# Keep the strands fixed at the scalp. The performance cache carries the delayed movement of the free lengths.
import sys
sys.path.insert(0,str(S.parents[1]/'SensualPrime/Authoring'))
from handoff_cast import groom
hair='/Game/AetherMecha/Characters/KiKi/Hair/'
gc=groom(actors['Bartender'],seq,label+'KiKi | sapphire silk',hair+'GR_KiKi_Sapphire',load(hair+'M_KiKi_Sapphire'),load(hair+'KiKi_AtTheRail_strands_cache'),u.Transform(),groom_sections(seq.get_tick_resolution().numerator/(seq.get_tick_resolution().denominator*24.)),[(0,True)])
g=gc.get_owner();g.tags=[mark];g.set_folder_path('Sensual Prime/Azure Cloud');g.set_actor_hidden_in_game(True)
glasses=json.loads((S/'GlassPath.json').read_text())
performance=json.loads((S/'ServicePath.json').read_text())
def prop(name,asset,start,stop=end):
    actor=spawn(u.StaticMeshActor,name,loc((0,1150,115)));c=actor.static_mesh_component
    c.set_mobility(u.ComponentMobility.MOVABLE);c.set_static_mesh(load(asset if asset.startswith('/') else B+'/Glass/SM_Azure_'+asset))
    actor.set_actor_enable_collision(False);actor.set_actor_hidden_in_game(True)
    flags=sec(bind(actor).add_track(u.MovieSceneVisibilityTrack)).get_all_channels()[0]
    flags.set_default(False);flags.add_key(u.FrameNumber(start),True)
    if stop<end:flags.add_key(u.FrameNumber(stop),False)
    return actor
def motion(o,xyz,rotations=None,scales=None):
    channels=track(o)
    for i,pos in enumerate(xyz):
        for ch,val in zip(channels[:3],loc(pos)):key(ch,i,val)
        if rotations is not None:
            for ch,val in zip(channels[3:6],rotations[i]):key(ch,i,val)
        if scales is not None:
            for ch,val in zip(channels[6:9],scales[i]):key(ch,i,val)
tumbler=prop('Cut crystal tumbler','Tumbler',118);motion(tumbler,glasses)
fill=[s['fill'] for s in performance];first_wet=next(i for i,v in enumerate(fill) if v>0.)
cordial=prop('Azure cordial | meniscus','Cordial',210)
motion(cordial,[(x,y,z+1.53*(1-f)) for (x,y,z),f in zip(glasses,fill)],
       scales=[(.88+.12*min(1.,f*15),.88+.12*min(1.,f*15),max(.001,f)) for f in fill])
def inertia(f):
    t=action_frame(f)
    if t<208 or t>248:return 0.
    return math.sin(min(t-208,40)*.38)*math.exp(-.082*(t-208))*min(1.,(t-208)*.42)
for n,(dx,dy,landing,floating_z,angle) in enumerate([(-1.38,1.35,3.35,7.30,16),(1.12,-1.48,3.45,6.95,-21),(1.38,1.10,5.38,5.65,-39)]):
    ice=prop('Hand-cut ice '+str(n+1),'Ice',118)
    pts=[(x+dx+.13*inertia(i),y+dy+.33*inertia(i),z+landing+(floating_z-landing)*f) for i,((x,y,z),f) in enumerate(zip(glasses,fill))]
    motion(ice,pts,[(8-3*f,5*f+3*inertia(i),angle+5*f+2.25*inertia(i)) for i,f in enumerate(fill)],[(.87,.87,.87)]*len(fill))
bottle=prop('House cordial | speed pourer','Decanter',0)
motion(bottle,[s['tip'] for s in performance],[(0,s['pitch'],s['yaw']) for s in performance])
# Tip and travelling liquid share the same animated bottle marks and clock.
for title,asset,material,show,hide in [('Cordial | free jet','GC_Azure_CordialFlight','Jet',134,209),('Cordial | filling and meniscus','GC_Azure_Filling','Azure',first_wet,210)]:
    flow=spawn(u.GeometryCacheActor,title,loc((-17,1142,128.55)))
    component=flow.get_geometry_cache_component();component.set_mobility(u.ComponentMobility.MOVABLE);component.set_cast_shadow(False)
    cache=load(B+'/Glass/'+asset);component.set_geometry_cache(cache);component.set_material(0,load(B+'/Glass/M_Azure_'+material))
    flow.set_actor_hidden_in_game(True);sec(bind(flow).add_track(u.MovieSceneVisibilityTrack),show,hide).get_all_channels()[0].set_default(True)
    clip=sec(bind(flow).add_track(u.MovieSceneGeometryCacheTrack),132,211);pp=clip.params;pp.geometry_cache_asset=cache;clip.params=pp
from patron_stage import stage as stage_patrons
stage_patrons(globals())
def lamp(name,position,target,cd,color,radius,cone):
    o=spawn(u.SpotLight,name,loc(position));c=o.light_component;c.set_mobility(u.ComponentMobility.MOVABLE);o.set_actor_rotation(u.MathLibrary.find_look_at_rotation(u.Vector(*loc(position)),u.Vector(*loc(target))),False)
    c.set_editor_property('intensity_units',u.LightUnits.CANDELAS);c.set_intensity(0);c.set_light_color(u.LinearColor(*color,1));c.set_attenuation_radius(radius);c.set_source_radius(12);c.set_inner_cone_angle(cone*.55);c.set_outer_cone_angle(cone);c.set_cast_shadows(False);c.set_volumetric_scattering_intensity(.09)
    floating(c,o,'Intensity','Intensity',[(0,cd),(end-1,cd)])
lamp('Amber over the rail',(62,1060,228),(0,983,148),37.,(1,.63,.40),260,53)
lamp('Burgundy rim',(-72,901,203),(0,990,148),39.,(1,.085,.035),220,53)
lamp('Back bar practical',(-57,1096,203),(-8,1180,154),16.,(1,.58,.49),260,51)
lamp('Cool edge',(30,1261,195),(-8,1180,150),32.,(.09,.27,1.),235,47)
blue=spawn(u.PointLight,'Reflected caustic',loc(glasses[0]));c=blue.light_component;c.set_mobility(u.ComponentMobility.MOVABLE);c.set_editor_property('intensity_units',u.LightUnits.CANDELAS);c.set_intensity(0.);c.set_light_color(u.LinearColor(.014,.38,1,1));c.set_attenuation_radius(54);c.set_source_radius(5.5);c.set_cast_shadows(False);c.set_volumetric_scattering_intensity(.13)
floating(c,blue,'Intensity','Intensity',[(i,.29*v**.84) for i,v in enumerate(fill)]);motion(blue,[[x,y,z+7] for x,y,z in glasses])
for wave,lo,hi,loud in [('Ryder_AtTheBar',RYDER,RYDER+129,VOICE_TRIM),('Cordial_over_ice',POUR,POUR+77,.80),('KiKi_Reply',KIKI,KIKI+56,1.38*VOICE_TRIM),('Glass_on_rail',GLIDE,GLIDE+63,.89),('Ice_on_brass',ICE,ICE+18,.82)]:
    tr=seq.add_track(u.MovieSceneAudioTrack);tr.set_display_name(wave.replace('_',' '));s=sec(tr,lo,hi);s.set_sound(load(B+'/Audio/SW_'+wave));s.set_range(lo,hi);s.get_all_channels()[0].set_default(loud)
from handoff_camera import SERVICE_SHOTS,camera_frame
# Establish the push, then stay with the receiver throughout his reach.
shots=[('The order',0,44,(222,1081,192),(206,1081,184),(-4,1075,138),(-3,1075,141),29),
       ('A hell of a day',44,132,(73,1114,159),(62,1100,157),(0,987,150),(0,988,151),51),
       ('The pour',132,210,(46,1096,155),(46,1096,155),(-15,1144,138.9),(-15,1144,138.9),47),
       ('KiKi serves',210,240,(42,1040,162),(42,1040,162),(-9,1175,149),(-9,1175,149),46),
       *SERVICE_SHOTS,
       ('Off shift',307,end,(70,1100,158),(61,1089,156),(-7,997,141),(-5,993,145),47)]
# The second beer engine is a foreground obstruction on the short dolly. Restore it on the cut.
for fixture in A.get_all_level_actors():
    p=fixture.get_actor_location()
    if isinstance(fixture,u.StaticMeshActor) and 3954<=p.x<=4048 and 1072<=p.y<=1140 and 126<=p.z<=197:
        s=sec(bind(fixture).add_track(u.MovieSceneVisibilityTrack),0,44);s.get_all_channels()[0].set_default(False)
cut=seq.add_track(u.MovieSceneCameraCutTrack);bc=base.find_tracks_by_type(u.MovieSceneCameraCutTrack)[0]
for s in list(bc.get_sections()):
    start=s.get_start_frame()
    if first<=start<first+end:bc.remove_section(s)
    elif start<first and s.get_end_frame()>first:s.set_end_frame(first)
for name,lo,hi,a,b,d,e,mm in shots:
    camera=spawn(u.CineCameraActor,name,loc(a));cc=camera.get_cine_camera_component();film=cc.filmback;film.sensor_width=36;film.sensor_height=20.25;cc.filmback=film
    cc.current_focal_length=mm;cc.current_aperture={'The order':8.,'The pour':3.8,'Blue on brass':6.3,'Across the rail':7.1}.get(name,4.5)
    fs=cc.focus_settings;fs.focus_method=u.CameraFocusMethod.MANUAL;cc.focus_settings=fs
    def cutto(s,t,binding,start,stop):
        strip=sec(t,start,stop);strip.set_camera_binding_id(s.get_binding_id(binding))
    cutto(seq,cut,bind(camera),lo,hi);pb=base.add_possessable(camera);pb.set_display_name(label+name);cutto(base,bc,pb,first+lo,first+hi)
    channels=track(camera);focus=[]
    service_shot=next((shot for shot in SERVICE_SHOTS if shot[0]==name),None)
    # Keep the preceding camera move on its original marks through the earlier cut.
    move_end=248 if name=='KiKi serves' else hi
    for f in range(lo,hi):
        x=(f-lo)/max(1,move_end-lo-1);v=x*x*(3-2*x)
        def blend(y,z):return [i*(1-v)+j*v for i,j in zip(y,z)]
        eye=blend(a,b);target=blend(d,e)
        if service_shot:
            eye,target,service_focus=camera_frame(service_shot,f)
        p=u.Vector(*loc(eye));at=u.Vector(*loc(target));r=u.MathLibrary.find_look_at_rotation(p,at)
        if f==lo:camera.set_actor_location_and_rotation(p,r,False,True)
        for ch,val in zip(channels,[p.x,p.y,p.z,0,r.pitch,r.yaw]):key(ch,f,val)
        focus.append((f,service_focus if service_shot and name!="Blue on brass" else (p-at).length()))
    floating(cc,camera,'ManualFocusDistance','FocusSettings.ManualFocusDistance',focus)
sub=base.add_track(u.MovieSceneSubTrack);sub.set_display_name('Ryder orders at the rail');s=sec(sub,first,first+end);s.set_sequence(seq);s.set_range(first,first+end)
# Let the nearby brass practical key skin and the cyan cordial read through the house grade.
for b in base.get_bindings():
    if str(b.get_display_name())=='House power | red grade':
        for t in b.get_tracks():
            if isinstance(t,u.MovieSceneFloatTrack):
                ch=t.get_sections()[0].get_all_channels()[0]
                clear_previous(ch,{2183,2184,2235,2236})
                for f,v in [(first-1,.97),(first,.23),(first+end-1,.23),(first+end,.97)]:key(ch,f,v)
for tr in base.find_tracks_by_type(u.MovieSceneAudioTrack):
    for s in tr.get_sections():
        snd=s.get_sound()
        if snd and s.get_start_frame()<=first<s.get_end_frame():
            print('BED',snd.get_name(),s.get_start_frame(),s.get_end_frame())
            if 'Sensual' in snd.get_name():
                ch=s.get_all_channels()[0]
                clear_previous(ch,{first+i for i in range(end)} | {2236+i for i in (0,12,22,130,149,179,215)})
                for f,v in DUCK:key(ch,first+f,v)
save(seq);save(base);assert L.save_current_level()
cfg_path=B+'/Edit/MRQ_RyderBar'
cfg=load(cfg_path) if E.does_asset_exist(cfg_path) else E.duplicate_asset(C+'/Edit/MRQ_SensualPrime1080',cfg_path)
out=cfg.find_or_add_setting_by_class(u.MoviePipelineOutputSetting);out.use_custom_playback_range=True;out.custom_start_frame=first;out.custom_end_frame=first+end;out.output_directory=u.DirectoryPath(str(S.parent/'RenderFrames'));out.file_name_format='{frame_number}';out.zero_pad_frame_numbers=6
save(cfg);print('EX47 SUCCESS')
