from pathlib import Path
import unreal as u
B='/Game/AetherMecha/Cinematics/RefluxCity/NightTransit'
l=u.get_editor_subsystem(u.LevelEditorSubsystem);worlds=u.get_editor_subsystem(u.UnrealEditorSubsystem);actors=u.get_editor_subsystem(u.EditorActorSubsystem)
assert l.load_level(B+'/L_NightTransit')
seq=u.load_asset(B+'/LS_Jay_NightTransit');world=worlds.get_editor_world()
cuts=next(t for t in seq.get_tracks() if isinstance(t,u.MovieSceneCameraCutTrack)).get_sections()
ranges=[(s.get_start_frame(),s.get_end_frame()) for s in cuts]
assert ranges[0][0]==0 and ranges[-1][1]==720 and all(a[1]==b[0] for a,b in zip(ranges,ranges[1:])),ranges
missing=[b.get_display_name() for b in seq.get_bindings() if not seq.locate_bound_objects(b,world)];assert not missing,missing
waves=[s.get_sound() for t in seq.get_tracks() if isinstance(t,u.MovieSceneAudioTrack) for s in t.get_sections()]
assert {w.get_name() for w in waves}=={'SW_X999_NoirBed','SW_Jay_Recollection','SW_LowerLine_Exchange'}
for track in seq.find_tracks_by_type(u.MovieSceneAudioTrack):
    sec=track.get_sections()[0]
    assert sec.get_start_frame()=={'SW_X999_NoirBed':0,'SW_Jay_Recollection':49,'SW_LowerLine_Exchange':234}[sec.get_sound().get_name()]
    if sec.get_sound().get_name()=='SW_LowerLine_Exchange':
        assert abs(sec.get_sound().duration-19.68)<.001
        assert sec.get_end_frame()==707,sec.get_end_frame()
cast=[a for a in actors.get_all_level_actors() if isinstance(a,u.SkeletalMeshActor)]
assert len(cast)==7
for a in cast:
    b=next(b for b in seq.get_bindings() if a in seq.locate_bound_objects(b,world))
    clip=next(t for t in b.get_tracks() if isinstance(t,u.MovieSceneSkeletalAnimationTrack)).get_sections()[0].params.animation
    assert clip.sequence_length>0
    print('RIDER',a.get_actor_label(),clip.get_name())
# Both native rigs must carry the dialogue, and the companion seat must stay
# directly under Ryder at the same height as Jay's adjacent window seat.
by_label={a.get_actor_label():a for a in actors.get_all_level_actors()}
for rider,label,active,quiet in [
        ('Jay','Jay / observation seat',[(2.5,8.6),(18.25,19.10),(19.45,19.67),(27.35,29.15)],[(10.,11.25),(22.99,24.35)]),
        ('Ryder','Ryder / aisle seat',[(10.,11.25),(22.99,24.35)],[(2.5,8.6),(17.15,19.67),(26.55,29.15)])]:
    a=by_label[label]
    clip=u.load_asset(B+'/A_'+rider+'_TrainExchange')
    target=a.skeletal_mesh_component.skeletal_mesh_asset
    assert clip.get_editor_property('skeleton')==target.skeleton
    suffixes=['Fcl_MTH_'+v for v in 'AIUEO']
    names=[str(n) for n in target.get_all_morph_target_names() if any(str(n).endswith(v) for v in suffixes)]
    assert len(names)==5 and all(u.AnimationLibrary.does_curve_exist(clip,n,u.RawCurveTrackTypes.RCT_FLOAT) for n in names)
    def peak(interval):
        values=[]
        for n in names:
            times,amplitudes=u.AnimationLibrary.get_float_keys(clip,n)
            values.extend(v for t,v in zip(times,amplitudes) if interval[0]<t<interval[1])
        return max(values)
    for window in active:
        assert peak(window)>.1,(rider,window,peak(window))
    for window in quiet:
        assert peak(window)<.03,(rider,window,peak(window))
ryder_glasses=by_label['Ryder / aisle seat'].skeletal_mesh_component
assert ryder_glasses.get_material(ryder_glasses.get_material_index('Ryder_Lens')).get_name()=='MI_Ryder_BulletinGlass'
rpos=by_label['Ryder / aisle seat'].get_actor_location()
jpos=by_label['Jay / observation seat'].get_actor_location()
spos=by_label['Companion seat / aisle side'].get_actor_location()
assert abs(rpos.x-jpos.x)<1 and 60<abs(rpos.y-jpos.y)<75 and abs(rpos.z-jpos.z)<1
assert abs(spos.x-rpos.x)+abs(spos.y-rpos.y)<1 and abs(spos.z+3-rpos.z)<1
for a in actors.get_all_level_actors():
    if a.get_actor_label().startswith('Neoma / by'):
        sk=a.skeletal_mesh_component
        for name in ('Linen','Crochet','Ivory'):
            i=sk.get_material_index('NM_'+name);assert i>=0 and sk.get_material(i).get_name()=='MI_Transit_'+name
    if isinstance(a,u.StaticMeshActor):
        asset=a.static_mesh_component.static_mesh
        assert not any(n in asset.get_name() for n in ('Canary','LineOrrery'))
        if asset.get_name()=='SM_EX47E_DealerPrint':advert=a
hair=next(a for a in actors.get_all_level_actors() if a.get_actor_label().startswith('Neoma / vent-combed'))
comp=hair.get_component_by_class(u.GroomComponent);assert comp.get_editor_property('groom_asset').get_name()=='GR_Neoma_Transit'
assert comp.get_editor_property('groom_cache').get_name()=='Neoma_RailBreeze_strands_cache'
assert advert
projection=next(b for b in seq.get_bindings() if advert in seq.locate_bound_objects(b,world))
rotation=next(t for t in projection.get_tracks() if isinstance(t,u.MovieScene3DTransformTrack))
keys=rotation.get_sections()[0].get_all_channels()[5].get_keys()
angles=[key.get_value() for key in keys]
assert len(angles)==121 and all(a>b for a,b in zip(angles,angles[1:])),angles[:5]
assert abs(angles[0]-angles[-1]-360.*30./23.)<.02
for slot in advert.static_mesh_component.get_material_slot_names():
    surface=advert.static_mesh_component.get_material(advert.static_mesh_component.get_material_index(slot))
    assert surface.get_editor_property('shading_model')==u.MaterialShadingModel.MSM_UNLIT
    driver=u.MaterialEditingLibrary.get_material_property_input_node(surface,u.MaterialProperty.MP_EMISSIVE_COLOR)
    assert 'fwidth(row)' in driver.get_editor_property('code')
print('VERIFIED DEALER DISPLAY',len(angles),'poses',round(angles[0]-angles[-1],2),'degrees')
by={a.get_actor_label():a for a in actors.get_all_level_actors()}
# Every interior key and the cavern return should carry the blue night palette.
for label in ('Blue return off the cavern',*[r+' / blue carriage practical' for r in ('Jay','Neoma','Rear bench','Far bench')]):
    c=by[label].light_component.get_light_color()
    assert c.b>c.g>c.r, (label,c)
night_post=by['Night stock'].get_editor_property('settings')
assert night_post.get_editor_property('lumen_final_gather_quality')>1.5
assert night_post.get_editor_property('depth_of_field_depth_blur_radius')>3.
layers=night_post.get_editor_property('weighted_blendables').get_editor_property('array')
assert any(x.get_editor_property('weight')==1. and x.get_editor_property('object').get_name()=='M_NightWardAir' for x in layers)
print('VERIFIED WARD ATMOSPHERE',len([a for a in by.values() if a.get_actor_label().startswith('Return steam ')]),'drift volumes')

surface_names=set()
for actor in by.values():
    if actor.get_actor_label().startswith(('Lower ward /','Night local / bolted girder')):
        sm=actor.static_mesh_component
        surface_names.update(mat.get_name() for mat in sm.get_materials() if mat)
assert {'M_NightWetBrick','M_NightWetBedrock','M_NightWetSteel'}<=surface_names,surface_names
lead=by['Azure Gate lead / Body'].static_mesh_component
glass=lead.get_material(lead.get_material_index('Windshield'))
assert glass.get_name()=='M_NightPressureGlass'
assert glass.get_editor_property('translucency_pass')==u.MaterialTranslucencyPass.MTP_BEFORE_DOF
assert by['Azure Gate lead / sealed visor helmet'].get_attach_parent_actor()==by['Night local / cab operator']
assert by['Azure Gate lead / instruments'].static_mesh_component.static_mesh.get_name()=='SM_KG_Instruments'

assert lead.get_material(lead.get_material_index('HeadlampLens')).get_name()=='M_NightHalogenLens'
for name in ('port headlamp','starboard headlamp'):
    lamp=by['Azure Gate lead / '+name].light_component
    color=lamp.get_light_color();assert color.r>color.g>color.b and lamp.volumetric_scattering_intensity>0
assert sum('WardOutage' in map(str,a.tags) for a in by.values())>=8
# Sample the cooked animation along the entire take in the same component space as the pole.
neoma=by['Neoma / by the vestibule rail'];rod=by['Vestibule / brushed grab rail']
center=neoma.get_actor_transform().inverse_transform_location(rod.get_actor_location())
grip=u.load_asset(B+'/A_Neoma_Local');opt=u.AnimPoseEvaluationOptions()
import math
radii=[];span=[]
for frame in range(0,720,8):
    pose=u.AnimPoseExtensions.get_anim_pose_at_time(grip,frame/24.,opt)
    for digit in ('Index','Middle','Ring','Little','Thumb'):
        chain=['J_Bip_R_'+digit+k for k in ('1','2','3','3_end')]
        pts=[u.AnimPoseExtensions.get_bone_pose(pose,b,u.AnimPoseSpaces.WORLD).translation-center for b in chain]
        for first,second in zip(pts,pts[1:]):
            dx,dy=second.x-first.x,second.y-first.y
            alpha=max(0.,min(1.,-(first.x*dx+first.y*dy)/max(.00001,dx*dx+dy*dy)))
            radii.append(math.hypot(first.x+alpha*dx,first.y+alpha*dy))
        if digit=='Middle':span.append((pts[0].x,pts[-1].x))
assert min(radii)>1.39 and max(radii)<4.3 and all(a<-.7 and b>.7 for a,b in span),(center,min(radii),max(radii),span[:1])
print('VERIFIED POLE',center,min(radii),max(radii),len(span),'poses')

assert l.load_level(B+'/L_RCN_NightDesk');news=u.load_asset(B+'/LS_RCN_NightDesk')
r=next(a for a in actors.get_all_level_actors() if isinstance(a,u.SkeletalMeshActor));clip=u.load_asset(B+'/A_RCN_LowerWardReport')
curves=[str(n) for n in r.skeletal_mesh_component.skeletal_mesh_asset.get_all_morph_target_names() if '_MTH_' in str(n) and u.AnimationLibrary.does_curve_exist(clip,n,u.RawCurveTrackTypes.RCT_FLOAT)]
assert len(curves)>=5 and not any(isinstance(t,u.MovieSceneAudioTrack) for t in news.get_tracks())
print('VERIFIED NIGHT LOCAL',ranges,curves)

