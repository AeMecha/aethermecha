"""Carry the Underworks circulation, border sign and recording into the moving pursuit."""
from pathlib import Path
import sys,json,math
import unreal as u
here=Path(__file__).resolve().parent;sys.path.insert(0,str(here));sys.path.insert(0,str(here.parents[1]/'SpyderTunnel/Authoring'))
import border_circulation as roots
from border_stage import curve,load,D,ingest,material
from pursuit_route import path,distance,axes,delta,N
A=u.get_editor_subsystem(u.EditorActorSubsystem);L=u.get_editor_subsystem(u.LevelEditorSubsystem);E=u.EditorAssetLibrary;V=u.Vector
B='/Game/AetherMecha/Cinematics/RefluxCity/SpyderEscape';VOICE=817
def mix_under_speech(sq):
    titles=('Alien World FX','Runner | wet skid and linkage','Aboms | approaching through the bypass')
    for track in sq.find_tracks_by_type(u.MovieSceneAudioTrack):
        if str(track.get_display_name()) not in titles:continue
        section=track.get_sections()[0];channels=section.get_all_channels()
        volume=next(ch for ch in channels if 'volume' in str(ch.get_name()).lower())
        for frame,value in [(VOICE-5,1.),(VOICE,.49),(VOICE+150,.49),(min(N-1,VOICE+159),1.)]:
            volume.add_key(u.FrameNumber(frame),value,interpolation=u.MovieSceneKeyInterpolation.LINEAR)
def apply(onset=False):
    level='/Game/AetherMecha/Cinematics/RefluxCity/SensualPrime/L_TheRuby_SensualPrime' if onset else B+'/L_Ruby_PumpRun'
    assert L.load_level(level);sq=load(B+'/Edit/LS_Spyder_PumpRun'+('_OnSet' if onset else ''));sq.modify()
    labels={a.get_actor_label():a for a in A.get_all_level_actors() if 'RubyPumpRun' in map(str,a.tags)}
    if any(str(t.get_display_name())=='09-B | Spyder at the junction' for t in sq.find_tracks_by_type(u.MovieSceneAudioTrack)):
        mix_under_speech(sq);assert E.save_loaded_asset(sq,False);return
    anchor=labels.get('Pump Run | stage origin')
    def spawn(cls,name,p):
        a=A.spawn_actor_from_class(cls,V(*p));a.set_actor_label(name);a.set_folder_path('Pump Run/Border check');a.tags=['RubyPumpRun','PumpCheck'];a.root_component.set_mobility(u.ComponentMobility.MOVABLE);a.set_actor_enable_collision(False)
        if anchor:a.attach_to_actor(anchor,'',u.AttachmentRule.KEEP_RELATIVE,u.AttachmentRule.KEEP_RELATIVE,u.AttachmentRule.KEEP_RELATIVE,False)
        return a
    def key(ch,f,v):ch.add_key(u.FrameNumber(int(f)),float(v),interpolation=u.MovieSceneKeyInterpolation.LINEAR)
    clock=sq.add_track(u.MovieSceneMaterialParameterCollectionTrack);clock.set_display_name('Stalker circulation');clock.set_editor_property('mpc',roots.clock())
    cs=clock.add_section();cs.set_range(0,N);hz=sq.get_tick_resolution()
    for f in (0,N-1):cs.add_scalar_parameter_key('Seconds',u.FrameNumber(round(f*hz.numerator/hz.denominator/24)),f/24,u.MovieSceneKeyInterpolation.LINEAR)
    changed=0
    for name,ob in labels.items():
        if not name.startswith('Abom ') or not isinstance(ob,u.GeometryCacheActor):continue
        layer=name.split(' | ')[-1]
        if layer not in ('Hide','Marrow','Alloy','Feelers'):continue
        c=ob.get_geometry_cache_component();c.modify();orig=c.get_material(0)
        c.set_material(0,roots.install_material(orig,'Pack'+layer,{'Hide':.52,'Marrow':.33,'Alloy':.26,'Feelers':.24}[layer],106))
        changed+=1
    assert changed==52,changed
    pilot=labels['Spyder | on the runner'];sk=pilot.skeletal_mesh_component.skeletal_mesh_asset
    animpath=D+'/A_Spyder_SaddleBorder'
    if not E.does_asset_exist(animpath):
        a=E.duplicate_asset(B+'/Performance/A_Spyder_Saddle',animpath);c=a.controller;c.open_bracket('Spyder | saddle dialogue',False)
        for n,scale in {'BRW_Sorrow':.78,'BRW_Surprised':.60,'EYE_Surprised':.86,'MTH_Down':.44}.items():
            curve(a,sk,c,n,[(f,amp*scale) for f,amp in [(0,.70),(71,.62),(114,.92),(205,.75),(384,.86),(548,.97),(675,.70),(718,.95),(782,.73),(807,.94),(847,.76),(875,.86),(922,.71),(966,.88),(971,.86)]])
        pickup=load(D+'/A_Spyder_BorderFear')
        for n in 'AIUEO':
            name=next(k for k in sk.get_all_morph_target_names() if str(k).endswith('Fcl_MTH_'+n))
            times,vals=u.AnimationLibrary.get_float_keys(pickup,name)
            timeline=[(0,0.),(VOICE-10,0.)]+[(VOICE-10+round(t*24),v) for t,v in zip(times,vals) if 0<t<7.5]+[(N-1,0.)]
            curve(a,sk,c,'MTH_'+n,timeline)
        c.close_bracket(False);assert E.save_loaded_asset(a,False)
    a=load(animpath);binding=next(b for b in sq.get_bindings() if str(b.get_display_name())==pilot.get_actor_label())
    sec=binding.find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack)[0].get_sections()[0];par=sec.params;par.animation=a;sec.params=par;sec.set_range(0,N)
    def box(n,p,size,mat):
        a=spawn(u.StaticMeshActor,n,p);c=a.static_mesh_component;c.set_static_mesh(load('/Engine/BasicShapes/Cube'));c.set_material(0,mat);a.set_actor_scale3d(V(*(i/100 for i in size)))
    # The shader's authored dimensions define the illuminated face across local Y and Z.
    x,y,z=-49.,5454.,214.;iron=load('/Game/AetherMecha/Cinematics/RefluxCity/SpyderTunnel/Set/M_Sump_Iron')
    box('Last switch | iron back',(x+1.9,y,z),(4,158,64),iron);box('Last switch | border indicator',(x-.55,y,z),(1.,152.,59.2),material())
    for side in (-1,1):box('Last switch | anchors '+str(side),(x+20,y+side*64,z),(38,4,9),iron)
    ride=json.loads((here.parent/'Source/Ride.json').read_text());cut=sq.find_tracks_by_type(u.MovieSceneCameraCutTrack)[0]
    def camera(n,lo,hi,lens,ap,positions):
        p,aim=positions(lo);actor=spawn(u.CineCameraActor,n,p);cc=actor.get_cine_camera_component();ref=labels['Spyder commits'].get_cine_camera_component()
        cc.filmback=ref.filmback;cc.post_process_settings=ref.post_process_settings;cc.post_process_blend_weight=1.;cc.current_focal_length=lens;cc.current_aperture=ap
        b=sq.add_possessable(actor);s=b.add_track(u.MovieScene3DTransformTrack).add_section();s.set_range(lo,hi);ch=s.get_all_channels()
        cb=sq.add_possessable(cc);cb.set_parent(b);track=cb.add_track(u.MovieSceneFloatTrack);track.set_property_name_and_path('ManualFocusDistance','FocusSettings.ManualFocusDistance');s=track.add_section();s.set_range(lo,hi);focus=s.get_all_channels()[0]
        fs=cc.focus_settings;fs.focus_method=u.CameraFocusMethod.MANUAL;fs.smooth_focus_changes=False;fs.manual_focus_distance=math.dist(p,aim);cc.focus_settings=fs
        for f in range(lo,hi):
            p,aim=positions(f);r=u.MathLibrary.find_look_at_rotation(V(*p),V(*aim))
            for c,v in zip(ch,(*p,0.,r.pitch,r.yaw,1,1,1)):key(c,f,v)
            key(focus,f,math.dist(p,aim))
        s=cut.add_section();s.set_range(lo,hi);s.set_camera_binding_id(sq.get_binding_id(b))
    split=next(s for s in cut.get_sections() if s.get_start_frame()==798);split.set_start_frame(839)
    camera('Last switch | border check ahead',798,839,38,5.6,lambda f:((x-264+((f-798)*.60),y-63+.6*(f-798),202+ .1*(f-798)),(x,y-7+.12*(f-798),z)))
    old=next(s for s in cut.get_sections() if s.get_start_frame()==860);old.set_start_frame(925)
    def face(f):
        t=(f-860)/65;s=distance(f/24);h=ride[f]['center'][2]
        cx,cy,_=path(s+126-8*t,34-8*t);ax,ay,_=path(s+1.,2.);return (cx,cy,h+103),(ax,ay,h+102)
    camera('Last switch | plea from the saddle',860,925,46,4.8,face)
    tr=sq.add_track(u.MovieSceneAudioTrack);tr.set_display_name('09-B | Spyder at the junction');s=tr.add_section();sound=load(D+'/SW_Spyder_BorderVoice');s.set_sound(sound);s.set_range(VOICE,VOICE+math.ceil(24*sound.duration))
    mix_under_speech(sq);assert E.save_loaded_asset(sq,False);assert L.save_current_level()
if __name__=='__main__':apply();apply(True);print('BORDER OK')

