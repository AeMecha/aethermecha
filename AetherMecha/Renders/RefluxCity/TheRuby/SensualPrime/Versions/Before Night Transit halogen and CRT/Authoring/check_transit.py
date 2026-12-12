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
assert len(waves)==1 and waves[0].get_name()=='SW_X999_NightTransit' and waves[0].duration==30.
cast=[a for a in actors.get_all_level_actors() if isinstance(a,u.SkeletalMeshActor)]
assert len(cast)==6
for a in cast:
    b=next(b for b in seq.get_bindings() if a in seq.locate_bound_objects(b,world))
    clip=next(t for t in b.get_tracks() if isinstance(t,u.MovieSceneSkeletalAnimationTrack)).get_sections()[0].params.animation
    assert clip.sequence_length>0
    print('RIDER',a.get_actor_label(),clip.get_name())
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
by={a.get_actor_label():a for a in actors.get_all_level_actors()}
lead=by['Azure Gate lead / Body'].static_mesh_component
assert lead.get_material(lead.get_material_index('Windshield')).get_name()=='M_Windshield'
assert by['Azure Gate lead / sealed visor helmet'].get_attach_parent_actor()==by['Night local / cab operator']
assert by['Azure Gate lead / instruments'].static_mesh_component.static_mesh.get_name()=='SM_KG_Instruments'
assert l.load_level(B+'/L_RCN_NightDesk');news=u.load_asset(B+'/LS_RCN_NightDesk')
r=next(a for a in actors.get_all_level_actors() if isinstance(a,u.SkeletalMeshActor));clip=u.load_asset(B+'/A_RCN_LowerWardReport')
curves=[str(n) for n in r.skeletal_mesh_component.skeletal_mesh_asset.get_all_morph_target_names() if '_MTH_' in str(n) and u.AnimationLibrary.does_curve_exist(clip,n,u.RawCurveTrackTypes.RCT_FLOAT)]
assert len(curves)>=5 and not any(isinstance(t,u.MovieSceneAudioTrack) for t in news.get_tracks())
print('VERIFIED NIGHT LOCAL',ranges,curves)

