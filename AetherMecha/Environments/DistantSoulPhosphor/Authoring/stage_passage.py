"""Photograph the installed wall relays and water and the two performers' timed reveal."""
import json,math
from pathlib import Path
import unreal as ue

ed=ue.get_editor_subsystem(ue.LevelEditorSubsystem)
ws=ue.get_editor_subsystem(ue.UnrealEditorSubsystem)
actors=ue.get_editor_subsystem(ue.EditorActorSubsystem)
assets=ue.EditorAssetLibrary
tools=ue.AssetToolsHelpers.get_asset_tools()
V=ue.Vector
root='/Game/AetherMecha/Cinematics/DistantSoul'
dest=root+'/Phosphor'
data=Path(__file__).resolve().parents[1]/'Source'
renders=Path('/mnt/MECHA/AetherMecha/Renders/DistantSoul/Phosphor')
take_length=169
assets.make_directory(dest)

def copy_asset(original,name):
    target=dest+'/'+name
    return assets.load_asset(target) if assets.does_asset_exist(target) else assets.duplicate_asset(original,target)

def level(original,name):
    target=dest+'/L_'+name
    if not assets.does_asset_exist(target):
        assert ed.load_level(original)
        assert ue.EditorLoadingAndSavingUtils.save_map(ws.get_editor_world(),target)
    assert ed.load_level(target)
    for a in actors.get_all_level_actors():
        if 'PhosphorCamera' in map(str,a.tags):actors.destroy_actor(a)

def camera(seq,cuts,label,start,end,lens):
    a=actors.spawn_actor_from_class(ue.CineCameraActor,V(0,0,0))
    a.set_actor_label(label);a.tags=['PhosphorCamera']
    cc=a.get_cine_camera_component()
    film=cc.filmback;film.sensor_width=36;film.sensor_height=15.1875;cc.filmback=film
    cc.current_focal_length=lens;cc.current_aperture=10 if 'reveal' not in label else 5.6
    fs=cc.focus_settings;fs.focus_method=ue.CameraFocusMethod.MANUAL;cc.focus_settings=fs
    bind=seq.add_possessable(a)
    transform=bind.add_track(ue.MovieScene3DTransformTrack).add_section();transform.set_range(start,end)
    c=transform.get_all_channels()
    for ch in c[6:]:ch.set_default(1.)
    cut=cuts.add_section();cut.set_range(start,end);cut.set_camera_binding_id(seq.get_binding_id(bind))
    component=seq.add_possessable(cc);component.set_parent(bind)
    prop=component.add_track(ue.MovieSceneFloatTrack);prop.set_property_name_and_path('ManualFocusDistance','FocusSettings.ManualFocusDistance')
    focus=prop.add_section();focus.set_range(start,end)
    return a,c[:6]+[focus.get_all_channels()[0]]

def key_camera(camera_data,frame,first,position,rotation,focus):
    actor,channels=camera_data
    for c,n in zip(channels,[position.x,position.y,position.z,rotation.roll,rotation.pitch,rotation.yaw,focus]):
        c.add_key(ue.FrameNumber(frame),n,interpolation=ue.MovieSceneKeyInterpolation.LINEAR)
    if first:actor.set_actor_location_and_rotation(position,rotation,False,True)

def render_settings(label,loc):
    p=copy_asset(root+'/Voices/MRQ_DistantSoul_'+loc,'MRQ_'+label)
    out=p.find_or_add_setting_by_class(ue.MoviePipelineOutputSetting)
    out.use_custom_playback_range=False;out.output_frame_step=1
    out.output_directory=ue.DirectoryPath(str(renders/label))
    assert assets.save_loaded_asset(p,False)

def eased(t):return t*t*(3-2*t)
def mix(a,b,t):return a+(b-a)*t

def travel(loc,v,t):
    s=.10*t+.90*eased(t)
    if loc=='Tunnel':
        side=(-1,-1,1)[v];y=(2860,4940,6500)[v]
        target=V(side*440.6,y,175);right=V(0,side,0);up=V(0,0,1)
        lens=(34.,33.,35.)[v];width=198.
        start=target+V(-side*(542,478,502)[v],side*(205,-210,210)[v],(12,28,-8)[v])
        end=target+V(-side*width*lens/36.,0,0)
        pos=mix(start,end,s)+V(0,side*16*math.sin(s*math.pi),7*math.sin(s*math.pi))
        aim=mix(target+V(-side*22,side*(-70,59,-66)[v],3),target,eased(min(1.,t/.85)))
        rr=ue.MathLibrary.find_look_at_rotation(pos,aim)
    else:
        target=V((-27,26,-62)[v],(-415,-433,-449)[v],-7.5)
        lens=(27.,30.,29.)[v];width=(174.,164.,177.)[v]
        right=V(1,0,0);up=V(0,-1,0)
        start=V(*[(150,18,210),(-204,-52,194),(185,-65,215)][v])
        end=target+V(0,.10,width*lens/36.)
        pos=mix(start,end,s)+V(0,11*math.sin(s*math.pi),34*math.sin(s*math.pi))
        aim=mix(target+V((37,-47,18)[v],-34,34),target,eased(min(1.,t/.85)))
        delta=aim-pos
        head=math.degrees(math.atan2(delta.y,delta.x))
        rr=ue.Rotator(0,math.degrees(math.atan2(delta.z,math.hypot(delta.x,delta.y))),mix(head,-90,eased(max(0.,min(1.,(t-.45)/.53)))))
    hf=width/2;vf=hf*1080/2560
    fw=ue.MathLibrary.get_forward_vector(rr);rt=ue.MathLibrary.get_right_vector(rr);cu=ue.MathLibrary.get_up_vector(rr)
    points=[]
    for x,y in [(-1,1),(1,1),(1,-1),(-1,-1)]:
        d=target+right*(hf*x)+up*(vf*y)-pos
        points.append([1280+2560*lens/36*d.dot(rt)/d.dot(fw),540-2560*lens/36*d.dot(cu)/d.dot(fw)])
    return pos,rr,(aim-pos).length(),points,lens

def save_scene(seq):
    assert assets.save_loaded_asset(seq,False)
    assert ed.save_current_level()

def set_relay_lighting():
    """Only the glow leaking back from the tube lights the receiving station."""
    lamps={}
    for actor in actors.get_all_level_actors():
        label=actor.get_actor_label()
        if label.startswith('Tram practical '):
            actor.light_component.set_intensity(0.)
        elif label.startswith('Phosphor spill '):
            index=int(label.rsplit(' ',1)[1])
            side=(-1,-1,1)[index];y=(2860,4940,6500)[index]
            position=V(side*404,y,191)
            aim=V(side*448,y,180)
            actor.set_actor_location_and_rotation(position,ue.MathLibrary.find_look_at_rotation(position,aim),False,True)
            lamp=actor.light_component
            lamp.set_light_color(ue.LinearColor(.29,.68,.60,1.))
            lamp.set_intensity(18.)
            lamp.set_attenuation_radius(152.)
            lamp.set_source_width(133.)
            lamp.set_source_height(57.)
            lamps[index]=actor
    assert set(lamps)=={0,1,2}
    return lamps

def key_relay_lights(seq,lamps):
    for i,actor in lamps.items():
        binding=seq.add_possessable(actor.light_component)
        track=binding.add_track(ue.MovieSceneFloatTrack)
        track.set_property_name_and_path('Intensity','Intensity')
        section=track.add_section();section.set_range(0,3*take_length)
        chan=section.get_all_channels()[0]
        for f in range(0,3*take_length,2):
            t=f/24.;phase=i*1.73
            # A tired ballast drifts, with an occasional soft dip.
            dip=max(0.,math.sin(2.6*t+phase))**18
            value=18.*(1.+.034*math.sin(5.1*t+phase)-.080*dip)
            chan.add_key(ue.FrameNumber(f),value,interpolation=ue.MovieSceneKeyInterpolation.LINEAR)

def stage_inserts():
    for loc in ('Tunnel','Forest'):
        for layer in ('Beauty','Matte'):
            label=loc+layer
            level(root+'/Reflections/L_'+label,label)
            for a in actors.get_all_level_actors():
                if isinstance(a,ue.LevelSequenceActor):
                    p=a.playback_settings;p.auto_play=False;a.set_editor_property('playback_settings',p);a.set_sequence(None)
                if isinstance(a,ue.SkeletalMeshActor):actors.destroy_actor(a)
            # These are empty inserts. The travelling performance continues in its own sequence.
            assert not any(isinstance(a,ue.SkeletalMeshActor) for a in actors.get_all_level_actors())
            name='LS_'+label
            seq=assets.load_asset(dest+'/'+name) if assets.does_asset_exist(dest+'/'+name) else tools.create_asset(name,dest,ue.LevelSequence,ue.LevelSequenceFactoryNew())
            for tr in list(seq.get_tracks()):seq.remove_track(tr)
            for b in list(seq.get_bindings()):b.remove()
            seq.set_display_rate(ue.FrameRate(24,1));seq.set_playback_start(0);seq.set_playback_end(3*take_length)
            cuts=seq.add_track(ue.MovieSceneCameraCutTrack)
            if loc=='Tunnel':key_relay_lights(seq,set_relay_lighting())
            tracks=[]
            for v in range(3):
                start=v*take_length
                cam=camera(seq,cuts,('Wall relay ' if loc=='Tunnel' else 'Stillwater ')+str(v+1),start,start+take_length,travel(loc,v,0)[4])
                points=[]
                for j in range(take_length):
                    pos,rot,focus,quad,_=travel(loc,v,j/(take_length-1))
                    key_camera(cam,start+j,j==0,pos,rot,focus);points.append(quad)
                tracks.append(points)
            if layer=='Beauty':(data/(loc+'.json')).write_text(json.dumps(tracks,separators=(',',':')))
            save_scene(seq);render_settings(label,loc);print('STAGED',label,flush=True)


if __name__=='__main__':stage_inserts()
