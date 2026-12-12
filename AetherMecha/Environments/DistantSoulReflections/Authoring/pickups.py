"""Photograph the relay and the pond, with matching surface mattes for the two feeds."""
from pathlib import Path
import json,math,os,unreal as u
E=u.EditorAssetLibrary
levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
worlds=u.get_editor_subsystem(u.UnrealEditorSubsystem)
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
tools=u.AssetToolsHelpers.get_asset_tools()
V=u.Vector
base='/Game/AetherMecha/Cinematics/DistantSoul'
folder=base+'/Reflections'
source=Path(__file__).resolve().parents[1]/'Source'
renders=Path('/mnt/MECHA/AetherMecha/Renders/DistantSoul/Reflections')
E.make_directory(folder)
length=121
def asset(name,cls,factory):
    path=folder+'/'+name
    return E.load_asset(path) if E.does_asset_exist(path) else tools.create_asset(name,folder,cls,factory)
def save(o):assert E.save_loaded_asset(o,False)
def spawn(cls,label,pos):
    a=actors.spawn_actor_from_class(cls,V(*pos));a.set_actor_label(label);a.tags=['MirrorPickup'];return a
def lerp(a,b,t):return a+(b-a)*t
def ease(x):
    x=max(0,min(1,x));return x*x*(3-2*x)
def section(track,a,b):
    s=track.add_section();s.set_range(a,b);return s
def key(c,f,v):c.add_key(u.FrameNumber(f),v,interpolation=u.MovieSceneKeyInterpolation.LINEAR)
def transform(seq,actor,start,end):
    binding=seq.add_possessable(actor)
    c=section(binding.add_track(u.MovieScene3DTransformTrack),start,end).get_all_channels()
    for scale in c[6:]:scale.set_default(1)
    return binding,c
def light(label,pos,aim,power,tint,radius,width):
    a=spawn(u.RectLight,label,pos)
    a.set_actor_rotation(u.MathLibrary.find_look_at_rotation(V(*pos),V(*aim)),False)
    c=a.light_component;c.set_mobility(u.ComponentMobility.MOVABLE);c.set_editor_property('intensity_units',u.LightUnits.LUMENS)
    c.set_intensity(power);c.set_light_color(u.LinearColor(*tint,1))
    c.set_editor_property('attenuation_radius',radius);c.set_editor_property('source_width',width)
    c.set_volumetric_scattering_intensity(.09);c.set_cast_shadows(False)
def relative(a,b):return V(a.x-b.x,a.y-b.y,a.z-b.z)
def projection(corners,cam,rot,lens):
    fw=u.MathLibrary.get_forward_vector(rot);rt=u.MathLibrary.get_right_vector(rot);up=u.MathLibrary.get_up_vector(rot)
    k=2560*lens/36
    points=[]
    for p in corners:
        d=relative(p,cam);depth=d.dot(fw)
        points.append([1280+k*d.dot(rt)/depth,540-k*d.dot(up)/depth])
    return points
def positions(forest,variant,t):
    # A measured truck past the shoulder, followed by a lens-axis landing.
    s=ease((t-.12)/.88); q=ease((t-.035)/.90); look=ease(t/.80)
    if forest:
        x=(-27,26,-62)[variant];y=(-415,-433,-449)[variant];z=-7.5
        width=(174,164,177)[variant];lens=(27,30,29)[variant];distance=width*lens/36
        target=V(x,y,z)
        start=V(*[(158,0,196),(-218,-68,182),(195,-93,193)][variant])
        hero=V(*[(-52,-217,-1),(114,-211,-1),(-77,-212,-1)][variant])
        h0=V((hero.x*.70+x*.30),(hero.y*.78+y*.22),94)
        end=V(x,y+.07,z+distance)
        cam=lerp(start,end,s)+V(20*math.sin(math.pi*s)*(1 if variant!=1 else -1),12*math.sin(math.pi*s),43*math.sin(math.pi*s))
        # Keep the camera roll level during the tilt to the bird's-eye view.
        remain=1-s
        aim=lerp(h0,target,look)
        if t>.88:
            cam.x=lerp(cam.x,x,ease((t-.88)/.12));cam.y=max(cam.y,y+.07)
        right=V(1,0,0);up=V(0,-1,0)
        yaw=math.degrees(math.atan2(y-hero.y,x-hero.x))-90
    else:
        side=(-1,-1,1)[variant];station=(2860,4940,6500)[variant]
        x=side*440.6;y=station;z=175.;lens=(34,31,37)[variant]
        width=198.;distance=width*lens/36
        target=V(x,y,z);right=V(0,side,0);up=V(0,0,1)
        hero=target+V(-side*(130 if variant!=1 else 141),side*(105 if variant!=1 else -110),-175)
        start=target+V(-side*(431,463,470)[variant],side*(150,-160,188)[variant],(7,22,-3)[variant])
        end=target+V(-side*distance,0,0)
        cam=lerp(start,end,s)+V(0,side*18*math.sin(math.pi*s),12*math.sin(math.pi*s))
        h0=target+V(-side*58,side*(47,-51,60)[variant],-17)
        aim=lerp(h0,target,look)
        yaw=math.degrees(math.atan2(y-hero.y,x-hero.x))-90
    # Preserve screen orientation as a tilted water plane straightens out.
    if forest:
        dir=relative(aim,cam)
        pitch=math.degrees(math.atan2(dir.z,math.hypot(dir.x,dir.y)))
        yaw0=math.degrees(math.atan2(h0.y-start.y,h0.x-start.x))
        live=math.degrees(math.atan2(dir.y,dir.x))
        heading=live+( -90-live )*ease((t-.50)/.48)
        rot=u.Rotator(0,pitch,heading)
    else:rot=u.MathLibrary.find_look_at_rotation(cam,aim)
    half=width/2;alt=half*1080/2560
    corners=[target+right*(half*a)+up*(alt*b) for a,b in [(-1,1),(1,1),(1,-1),(-1,-1)]]
    return cam,rot,hero,yaw,lens,projection(corners,cam,rot,lens),relative(aim,cam).length()
mat=asset('M_SurfaceMatte',u.Material,u.MaterialFactoryNew())
L=u.MaterialEditingLibrary
mat.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
mat.set_editor_property('two_sided',True)
L.delete_all_material_expressions(mat)
green=L.create_material_expression(mat,u.MaterialExpressionConstant3Vector);green.constant=u.LinearColor(0,2,0,1)
assert L.connect_material_property(green,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
L.recompile_material(mat);save(mat)
for loc in ('Tunnel','Forest'):
    if os.environ.get('SURFACE_LOCATION',loc)!=loc:continue
    forest=loc=='Forest'
    for matte in (False,True):
        label=loc+('Matte' if matte else 'Beauty')
        mpath=folder+'/L_'+label
        if not E.does_asset_exist(mpath):
            assert levels.load_level(base+'/Voices/L_DistantSoul_'+loc)
            assert u.EditorLoadingAndSavingUtils.save_map(worlds.get_editor_world(),mpath)
        assert levels.load_level(mpath)
        for a in actors.get_all_level_actors():
            if 'MirrorPickup' in map(str,a.tags):actors.destroy_actor(a)
        found={a.get_actor_label():a for a in actors.get_all_level_actors()}
        for actor in found.values():
            if isinstance(actor,u.LevelSequenceActor):
                p=actor.playback_settings;p.auto_play=False;actor.set_editor_property('playback_settings',p)
        hero=found['Lhaeira | forest song' if forest else 'Jay | lower line']
        hero.set_actor_hidden_in_game(False)
        # Light the edge of the performer's cheek and the bezel/bank in the same shot.
        if forest:
            for a in actors.get_all_level_actors():
                if not isinstance(a,u.StaticMeshActor) or not a.static_mesh_component.static_mesh:continue
                if 'GladeCrown' not in a.static_mesh_component.static_mesh.get_name():continue
                c,_=a.get_actor_bounds(False)
                if abs(c.x+265)<5 and abs(c.y+146)<5:a.set_actor_location(a.get_actor_location()+V(-720,0,0),False,True)
                if abs(c.x-444)<5 and abs(c.y+291)<5:a.set_actor_location(a.get_actor_location()+V(700,0,0),False,True)
            light('Pond return',(-94,-390,165),(5,-204,139),430,(.49,.32,1),650,106)
            light('Tree side rim',(115,-98,243),(20,-209,135),620,(.86,.31,.68),610,97)
        else:
            for v in range(3):
                side=(-1,-1,1)[v];y=(2860,4940,6500)[v]
                light('Phosphor spill '+str(v),(side*420,y,178),(side*230,y,139),720,(.52,.31,1),625,151)
                light('Tram practical '+str(v),(side*170,y-186,287),(side*387,y,145),1150,(.88,.58,.33),720,102)
        if matte:
            if forest:found['Stillwater | rippled surface'].static_mesh_component.set_material(0,mat)
            else:
                changed=0
                for a in found.values():
                    if not isinstance(a,u.StaticMeshActor):continue
                    c=a.static_mesh_component
                    for j,n in enumerate(c.get_material_slot_names()):
                        if str(n).split('.')[0]=='GhostGlass':
                            c.set_material(j,mat);changed+=1
                assert changed>=3,changed
        seq=asset('LS_'+label,u.LevelSequence,u.LevelSequenceFactoryNew())
        for track in list(seq.get_tracks()):seq.remove_track(track)
        for binding in list(seq.get_bindings()):binding.remove()
        seq.set_display_rate(u.FrameRate(24,1));seq.set_playback_start(0);seq.set_playback_end(3*length)
        actorbind,body=transform(seq,hero,0,3*length)
        skel=actorbind.add_track(u.MovieSceneSkeletalAnimationTrack)
        clip=E.load_asset(base+'/Counterpoint/A_DistantSoul_'+('Lhaeira' if forest else 'Jay'))
        if forest:clip=E.load_asset(folder+'/A_Lhaeira_PondGaze');assert clip
        ctrack=seq.add_track(u.MovieSceneCameraCutTrack)
        history=[]
        for v in range(3):
            first=v*length;end=first+length
            camactor=spawn(u.CineCameraActor,'Stillwater '+str(v+1) if forest else 'Receiving station '+str(v+1),(0,0,0))
            cc=camactor.get_cine_camera_component();film=cc.filmback;film.sensor_width=36;film.sensor_height=15.1875;cc.filmback=film
            cc.current_focal_length=positions(forest,v,0)[4];cc.current_aperture=11
            fs=cc.focus_settings;fs.focus_method=u.CameraFocusMethod.MANUAL;cc.focus_settings=fs
            cb,keys=transform(seq,camactor,first,end)
            sc=section(ctrack,first,end);sc.set_camera_binding_id(seq.get_binding_id(cb))
            cp=seq.add_possessable(cc);cp.set_parent(cb);ft=cp.add_track(u.MovieSceneFloatTrack)
            ft.set_property_name_and_path('ManualFocusDistance','FocusSettings.ManualFocusDistance');focus=section(ft,first,end).get_all_channels()[0]
            motion=section(skel,first,end);params=motion.params;params.animation=clip
            params.play_rate=u.MovieSceneTimeWarpExtensions.make_time_warp(1.0 if forest else .30);motion.params=params
            records=[]
            for j in range(length):
                t=j/(length-1)
                pos,rr,h,yaw,_,quad,d=positions(forest,v,t);f=first+j
                for ch,val in zip(keys,[pos.x,pos.y,pos.z,rr.roll,rr.pitch,rr.yaw]):key(ch,f,val)
                key(focus,f,d)
                for ch,val in zip(body,[h.x,h.y,h.z,0,0,yaw+lerp(-15 if v!=1 else 13,0,ease(t/.53))]):key(ch,f,val)
                if j==0:camactor.set_actor_location_and_rotation(pos,rr,False,True)
                records.append(quad)
            history.append(records)
        if not matte:(source/(loc+'.json')).write_text(json.dumps(history,separators=(',',':')))
        player=spawn(u.LevelSequenceActor,'Surface pickup | '+label,(0,0,0));player.set_sequence(seq)
        save(seq);assert levels.save_current_level()
        pp=folder+'/MRQ_'+label
        preset=E.load_asset(pp) if E.does_asset_exist(pp) else E.duplicate_asset(base+'/Voices/MRQ_DistantSoul_'+loc,pp)
        o=preset.find_or_add_setting_by_class(u.MoviePipelineOutputSetting);o.output_directory=u.DirectoryPath(str(renders/label))
        o.output_frame_step=1;o.use_custom_playback_range=False;save(preset)
        print('PICKUP',label,3*length,flush=True)
