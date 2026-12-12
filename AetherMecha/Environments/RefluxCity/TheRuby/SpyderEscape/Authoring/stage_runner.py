"""Stage the same chase in the review level and as the last shot of the club master."""
import unreal as u,sys,math,json
from pathlib import Path
here=Path(__file__).resolve().parent;S=here.parent/'Source';E=u.EditorAssetLibrary;T=u.AssetToolsHelpers.get_asset_tools()
A=u.get_editor_subsystem(u.EditorActorSubsystem);L=u.get_editor_subsystem(u.LevelEditorSubsystem)
C='/Game/AetherMecha/Cinematics/RefluxCity';B=C+'/SpyderEscape';old=C+'/SpyderTunnel';club=C+'/SensualPrime';V=u.Vector
sys.path.insert(0,str(here))
from pursuit_route import N
from pursuit_stage import install,SHOTS,camera,lens_focus
def unwrap(v,prev):return v if prev is None else prev+(v-prev+180.)%360.-180.
sys.path.insert(0,str(here.parents[1]/'SensualPrime/Authoring'))
from handoff_cast import groom
ride=json.loads((S/'Ride.json').read_text())
def load(s):
 a=E.load_asset(s);assert a,s;return a
def key(ch,f,val):ch.add_key(u.FrameNumber(f),float(val),interpolation=u.MovieSceneKeyInterpolation.LINEAR)
def stage(onset):
 tag='RubyPumpRun';name='LS_Spyder_PumpRun'+('_OnSet' if onset else '');mp=club+'/L_TheRuby_SensualPrime' if onset else B+'/L_Ruby_PumpRun'
 if E.does_asset_exist(mp):
    assert L.load_level(mp)
    for a in A.get_all_level_actors():
        if tag in map(str,a.tags):A.destroy_actor(a)
 else:assert L.new_level(mp,False)
 def spawn(cls,n,pos):
    ob=A.spawn_actor_from_class(cls,V(*pos));ob.set_actor_label(n);ob.set_folder_path('Pump Run');ob.tags=[tag];ob.root_component.set_mobility(u.ComponentMobility.MOVABLE);return ob
 def mesh(path,n,p=(0,0,0)):
    ob=spawn(u.StaticMeshActor,n,p);ob.static_mesh_component.set_static_mesh(load(path));ob.set_actor_enable_collision(False);return ob
 def attach(ob,parent):
    rule=u.AttachmentRule.KEEP_RELATIVE;ob.attach_to_actor(parent,'',rule,rule,rule,False)
 def light(n,xyz,color,power,radius,spot=False):
    ob=spawn(u.SpotLight if spot else u.PointLight,n,xyz);c=ob.spot_light_component if spot else ob.point_light_component
    c.set_editor_property('intensity_units',u.LightUnits.LUMENS);c.set_intensity(power);c.set_light_color(u.LinearColor(*color,1));c.set_editor_property('attenuation_radius',radius);c.set_editor_property('source_radius',5.);c.set_cast_shadows(True);c.set_volumetric_scattering_intensity(.55)
    return ob
 path=B+'/Edit/'+name;seq=load(path) if E.does_asset_exist(path) else T.create_asset(name,B+'/Edit',u.LevelSequence,u.LevelSequenceFactoryNew())
 for tr in list(seq.get_tracks()):seq.remove_track(tr)
 for b in list(seq.get_bindings()):b.remove()
 seq.delete_marked_frames();seq.set_display_rate(u.FrameRate(24,1));seq.set_playback_start(0);seq.set_playback_end(N);seq.set_work_range_end(N/24)
 def xf(a,s=0,e=N):
    b=seq.add_possessable(a);sec=b.add_track(u.MovieScene3DTransformTrack).add_section();sec.set_range(s,e);ch=sec.get_all_channels()
    xyz=a.get_actor_location();rot=a.get_actor_rotation()
    for c,v in zip(ch,(xyz.x,xyz.y,xyz.z,rot.roll,rot.pitch,rot.yaw,1,1,1)):c.set_default(v)
    return b,ch
 mesh(B+'/Set/SM_Pursuit_Vault','Underworks | mill bypass cross-passages')
 mesh(B+'/Set/SM_Pursuit_Flood','Underworks | displaced floodwater')
 shell=mesh(B+'/Set/SM_Runner_Cradle','Sump runner | isolated saddle');_,root=xf(shell)
 pilot=spawn(u.SkeletalMeshActor,'Spyder | on the runner',(0,0,0));sk=pilot.skeletal_mesh_component;sk.set_skeletal_mesh_asset(load('/Game/AetherMecha/Characters/Spyder/SK_Spyder'));sk.set_forced_lod(1);pilot.set_actor_enable_collision(False)
 attach(pilot,shell);a=load(B+'/Performance/A_Spyder_Saddle');sk.set_animation_mode(u.AnimationMode.ANIMATION_SINGLE_NODE);sk.set_animation(a)
 b=seq.add_possessable(pilot);ss=b.add_track(u.MovieSceneSkeletalAnimationTrack).add_section();ss.set_range(0,N);args=ss.params;args.animation=a;ss.params=args
 mask=load('/Game/AetherMecha/Environments/RefluxCity/OpeningDream/Grooms/CloudWind/M_CloudCardMask')
 for sl in ('Chestnut','CopperLocks','DeepLocks','Beard','Whisker'):sk.set_material(sk.get_material_index('Spyder_'+sl),mask)
 g=groom(pilot,seq,'Spyder | saddle wind',old+'/Performance/GR_Spyder_Surveyor',load(old+'/Performance/M_Spyder_Chestnut'),load(old+'/Performance/Spyder_BacktrackFollow_strands_cache'),u.Transform(),[(0,N,.68,0)])
 g.get_owner().tags=[tag];g.get_owner().set_folder_path('Pump Run')
 for f,row in enumerate(ride):
    for ch,v in zip(root,[*row['center'],row['pitch'],row['bank'],-math.degrees(row['heading'])]):key(ch,f,v)
 for side in ('Port','Starboard'):
    for part,origin,end in [('Upper','hip','knee'),('Lower','knee','ankle'),('Foot','ankle',None)]:
        ob=mesh(B+'/Set/SM_Runner_'+side+part,'Sump runner | '+side+' '+part);_,chs=xf(ob);last=None
        for f,row in enumerate(ride):
            leg=row['feet'][side];start=leg[origin]
            if end:
                d=V(*[(y-x)/86 for x,y in zip(start,leg[end])]);q=u.Rotator(yaw=-math.degrees(row['heading'])).quaternion();d=u.Rotator(yaw=math.degrees(row['heading'])).quaternion().rotate_vector(d)
                norm=math.sqrt(2*(1-d.z));r=(q*u.Quat(d.y/norm,-d.x/norm,0,(1-d.z)/norm)).rotator();angles=[r.roll,r.pitch,r.yaw]
            else:angles=[leg['toe'],0.,-math.degrees(leg['heading'])]
            angles=[unwrap(v,last[i] if last else None) for i,v in enumerate(angles)];last=angles
            for ch,v in zip(chs,[*start,*angles]):key(ch,f,v)
 install(dict(globals(),**locals()))
 for sg in (-1,1):
    ob=light('Runner | dipped work beam '+str(sg),(sg*52,49,23),(1,.59,.30),790,970,True);ob.spot_light_component.set_volumetric_scattering_intensity(.24);ob.spot_light_component.set_editor_property('inner_cone_angle',11.);ob.spot_light_component.set_editor_property('outer_cone_angle',21.);ob.set_actor_rotation(u.Rotator(0,-7,90+sg*5),False);attach(ob,shell)
 face=light('Console | amber reflection',(5,59,104),(.90,.65,.49),62,155);face.point_light_component.set_editor_property('source_radius',13.);attach(face,shell)
 rim=light('Runner | instrument spill',(-34,-24,87),(.13,.42,.54),77,133);attach(rim,shell)
 belly=light('Runner | skid light reflected from the flood',(0,6,-67),(.39,.32,.26),54,163);belly.point_light_component.set_cast_shadows(False);belly.point_light_component.set_editor_property('source_radius',11.);attach(belly,shell)
 fog=spawn(u.ExponentialHeightFog,'Pump run | sump mist',(0,0,17));fc=fog.component
 for k,val in [('enable_volumetric_fog',True),('volumetric_fog_distance',4500.),('fog_density',.022),('fog_height_falloff',.32),('start_distance',16.),('fog_inscattering_luminance',u.LinearColor(.0009,.001,.0013,1))]:fc.set_editor_property(k,val)
 if onset:fc.set_visibility(False)
 # Local camera grades work in the detached set as well as the review map.
 cuts=seq.add_track(u.MovieSceneCameraCutTrack)
 for lo,hi,label,lens,ap in SHOTS:
    ob=spawn(u.CineCameraActor,label,(0,0,0));cc=ob.get_cine_camera_component();film=cc.filmback;film.sensor_width=36;film.sensor_height=20.25;cc.filmback=film;cc.current_focal_length=lens;cc.current_aperture=ap;fs=cc.focus_settings;fs.focus_method=u.CameraFocusMethod.MANUAL;cc.focus_settings=fs
    pp=cc.post_process_settings
    for k,v in [('auto_exposure_min_brightness',2.15),('auto_exposure_max_brightness',2.15),('auto_exposure_bias',0.),('bloom_intensity',.36),('motion_blur_amount',.26 if lo==256 else (.31 if lo in (77,679) else .42)),('vignette_intensity',.26),('dynamic_global_illumination_method',u.DynamicGlobalIlluminationMethod.NONE),('reflection_method',u.ReflectionMethod.SCREEN_SPACE)]:
        pp.set_editor_property('override_'+k,True);pp.set_editor_property(k,v)
    cc.post_process_settings=pp;cc.post_process_blend_weight=1
    bind,ch=xf(ob,lo,hi);sec=cuts.add_section();sec.set_range(lo,hi);sec.set_camera_binding_id(seq.get_binding_id(bind));cb=seq.add_possessable(cc);cb.set_parent(bind);ft=cb.add_track(u.MovieSceneFloatTrack);ft.set_property_name_and_path('ManualFocusDistance','FocusSettings.ManualFocusDistance');s=ft.add_section();s.set_range(lo,hi);focus=s.get_all_channels()[0]
    last=None
    for f in sorted(set([*range(lo,hi,2),hi-1])):
        eye,at,roll=camera(lo,f,ride[f]['center']);ep=V(*eye);tp=V(*at);rot=u.MathLibrary.find_look_at_rotation(ep,tp);yaw=unwrap(rot.yaw,last);last=yaw
        for c,v in zip(ch,[*eye,roll,rot.pitch,yaw]):key(c,f,v)
        key(focus,f,lens_focus(lo,f,eye,at))
        if f==lo:ob.set_actor_location(ep,False,False);ob.set_actor_rotation(rot,False)
    mark=u.MovieSceneMarkedFrame();mark.frame_number=u.FrameNumber(lo);mark.label=label;seq.add_marked_frame(mark)
 from pursuit_route import SCRAPE_FRAME
 mark=u.MovieSceneMarkedFrame();mark.frame_number=u.FrameNumber(SCRAPE_FRAME);mark.label='Mercury tip | service pipe';seq.add_marked_frame(mark)
 for k,title in [('Music','Alien World FX'),('Footfalls','Runner | wet skid and linkage'),('Horde','Aboms | approaching through the bypass')]:
    tr=seq.add_track(u.MovieSceneAudioTrack);tr.set_display_name(title);s=tr.add_section();s.set_sound(load(B+'/Audio/SW_Runner_'+k));s.set_range(0,N)
 if not onset:
    pl=spawn(u.LevelSequenceActor,'Play | pump run',(0,0,0));pl.set_sequence(seq);opts=pl.playback_settings;opts.auto_play=opts.hide_hud=opts.hide_player=True;pl.set_editor_property('playback_settings',opts)
    spawn(u.PlayerStart,'Service landing',(155,-980,100))
 else:
    actors=[ob for ob in A.get_all_level_actors() if tag in map(str,ob.tags)]
    anchor=spawn(u.TargetPoint,'Pump Run | stage origin',(0,0,0));rule=u.AttachmentRule.KEEP_WORLD
    for ob in actors:
        if ob==fog or ob.get_attach_parent_actor():continue
        ob.attach_to_actor(anchor,'',rule,rule,rule,False)
    anchor.set_actor_location(V(90000,0,0),False,False)
    master=load(club+'/Edit/LS_SensualPrime_WithSpyder')
    track=master.find_tracks_by_type(u.MovieSceneCinematicShotTrack)[0]
    for sec in list(track.get_sections()):
        if sec.get_sequence()==seq:track.remove_section(sec)
    end=max(sec.get_end_frame() for sec in track.get_sections() if sec.get_sequence().get_name()!='LS_Reflux_HoldLine_OnSet');ss=track.add_section();ss.set_sequence(seq);ss.set_range(end,end+N);ss.set_shot_display_name('After the power cut | the mill bypass pursuit');tail=max(sec.get_end_frame() for sec in track.get_sections());master.set_playback_end(tail);master.set_work_range_end(tail/24)
    for binding in list(master.get_bindings()):
        if str(binding.get_display_name())=='Pump run | sump mist':
            for child in list(binding.get_child_possessables()):child.remove()
            binding.remove()
    b=master.add_possessable(fog);bb=master.add_possessable(fc);bb.set_parent(b);tr=bb.add_track(u.MovieSceneBoolTrack);tr.set_property_name_and_path('bVisible','bVisible');sec=tr.add_section();sec.set_range(end,end+N);sec.get_all_channels()[0].set_default(True)
    assert E.save_loaded_asset(master,False);print('AFTER BLACKOUT',end,end+N)
 sys.path.insert(0,str(here))
 from shot_finish import finish
 finish(seq,[a for a in A.get_all_level_actors() if tag in map(str,a.tags)])
 assert E.save_loaded_asset(seq,False);assert L.save_current_level()
if __name__=='__main__':
 stage(False)
 preset=B+'/Edit/MRQ_PumpRun1080';cfg=load(preset) if E.does_asset_exist(preset) else E.duplicate_asset(old+'/Edit/MRQ_Underworks1080',preset);s=cfg.find_or_add_setting_by_class(u.MoviePipelineOutputSetting);s.output_directory=u.DirectoryPath('/mnt/MECHA/AetherMecha/Renders/RefluxCity/TheRuby/SensualPrime/PumpRunFrames');s.use_custom_playback_range=False;aa=cfg.find_or_add_setting_by_class(u.MoviePipelineAntiAliasingSetting);aa.temporal_sample_count=2;aa.spatial_sample_count=1;assert E.save_loaded_asset(cfg,False)
 stage(True)
 from border_pursuit import apply as stage_border
 stage_border();stage_border(True)
 from pump_cabin_stage import assets,sequences,pickup_configs
 assets();sequences();pickup_configs()
 print('EX47 SUCCESS')
