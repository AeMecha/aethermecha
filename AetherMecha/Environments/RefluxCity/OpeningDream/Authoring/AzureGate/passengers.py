"""Attach the combed strand assets to the animated heads, drive bounded draft caches, and stage the waiting performances."""
import json,gzip,sys
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'KilnFoundry'))
from scene import *
dest=root+'/AzureGate'
out=here.parents[1]/'Source/AzureGate'
cast=dest+'/Passengers'
def wait(name):
    p=cast+'/A_AzureGate_'+name
    clip=duplicate(root+'/Performance/A_PlatformWait_'+name,p)
    with gzip.open(out/('Wait_'+name+'.json.gz'),'rt') as f:tracks=json.load(f)
    pose=json.loads((out.parent/('Platform_'+('patron' if name=='Commuter' else 'miner')+'_pose.json')).read_text())
    c=clip.controller;c.open_bracket('Wait for the inbound local',False)
    for bone,rows in tracks.items():
        vals=rows if any(any(abs(a-b)>1e-6 for a,b in zip(row,rows[0])) for row in rows[1:]) else rows[:1]
        assert c.set_bone_track_keys(bone,[u.Vector(*v[:3]) for v in vals],[u.Quat(*v[3:]) for v in vals],[u.Vector(*pose[bone][4])]*len(vals),False),bone
    c.close_bracket(False);save(clip);return clip
def conversion():
    v=u.GroomConversionSettings();v.set_editor_property('rotation',u.Vector());v.set_editor_property('scale',u.Vector(1,1,1));return v
def hair_import(name,options):
    t=u.AssetImportTask();t.filename=str(out/(name+'.abc'));t.destination_path=cast;t.automated=True;t.save=True;t.factory=u.HairStrandsFactory();t.options=options
    T.import_asset_tasks([t])
def groom_assets(name):
    if name=='Tomas':
        return tuple(u.load_asset(root+'/'+suffix) for suffix in (
            'Grooms/CloudWind/GR_Jay_CloudLayers','Grooms/CloudWind/M_CloudFeather',
            'CloudUpdraft/Jay_CloudUpdraft_guides_cache'))
    gn='GR_'+name+'_Locks';cn='GC_'+name+'_Locks'
    if not E.does_asset_exist(cast+'/'+gn):
        o=u.GroomImportOptions();o.set_editor_property('conversion_settings',conversion());hair_import(gn,o)
    g=u.load_asset(cast+'/'+gn);assert g
    mc={'Harlan':((.018,.016,.013),(.112,.106,.085)),'Ivo':((.024,.023,.022),(.16,.16,.15)),'Tomas':((.004,.003,.003),(.041,.032,.025)),'Commuter':((.014,.015,.018),(.09,.086,.088))}
    dark,light=mc[name]
    mat=duplicate(root+'/Grooms/M_Jay_Fibers',cast+'/M_'+name+'_Fibers')
    lerp=M.get_material_property_input_node(mat,u.MaterialProperty.MP_BASE_COLOR)
    colors=[n for n in M.get_inputs_for_material_expression(mat,lerp) if isinstance(n,u.MaterialExpressionConstant3Vector)]
    assert len(colors)==2
    for n,val in zip(sorted(colors,key=lambda n:n.get_editor_property('constant').r),[dark,light]):n.set_editor_property('constant',u.LinearColor(*val,1))
    M.get_material_property_input_node(mat,u.MaterialProperty.MP_SPECULAR).set_editor_property('r',.20)
    M.get_material_property_input_node(mat,u.MaterialProperty.MP_ROUGHNESS).set_editor_property('r',.43)
    M.recompile_material(mat);save(mat)
    slots=g.get_editor_property('hair_groups_materials')
    sl=slots[0] if slots else u.HairGroupsMaterial();sl.set_editor_property('material',mat);g.set_editor_property('hair_groups_materials',[sl]);save(g)
    if not E.does_asset_exist(cast+'/'+cn+'_strands_cache'):
        o=u.GroomCacheImportOptions();s=o.get_editor_property('import_settings')
        for k,v in dict(groom_asset=u.SoftObjectPath(g.get_path_name()),import_groom_cache=True,import_groom_asset=False,import_type=u.GroomCacheImportType.STRANDS,override_conversion_settings=True,conversion_settings=conversion()).items():s.set_editor_property(k,v)
        o.set_editor_property('import_settings',s);hair_import(cn,o)
    ca=u.load_asset(cast+'/'+cn+'_strands_cache');assert ca
    return g,mat,ca
def attach_hair(actor,mesh_component,model,bone):
    mesh=mesh_component.skeletal_mesh_asset
    if model=='Tomas':
        # The shared skeleton's head pivot is displaced from this miner's mesh bind pose.
        geometry=u.DynamicMesh()
        u.GeometryScript_AssetUtils.copy_mesh_from_skeletal_mesh(mesh,geometry,u.GeometryScriptCopyMeshFromAssetOptions(),u.GeometryScriptMeshReadLOD())
        _,bones=u.GeometryScript_BoneWeights.get_all_bones_info(geometry)
        head=next(b.world_transform for b in bones if str(b.name).replace(' ','-')==bone)
    else:
        head=u.AnimPoseExtensions.get_bone_pose(u.AnimPoseExtensions.get_reference_pose(mesh.skeleton),bone,u.AnimPoseSpaces.WORLD)
    snap=u.AttachmentRule.SNAP_TO_TARGET
    actor.attach_to_component(mesh_component,bone,snap,snap,snap,False)
    relative=u.MathLibrary.invert_transform(head)
    if model=='Tomas':
        # Both scalp meshes use centimeters and +Y forward. Register the crown and temples.
        fit=u.Transform();fit.translation=u.Vector(0.,-.15,5.9)
        relative=u.MathLibrary.compose_transforms(fit,relative)
    actor.set_actor_relative_transform(relative,False,True)

def dress_tomas(actor,hair):
    sys.path.insert(0,str(here))
    from bench_wardrobe import expose_scalp,fit_pockets
    expose_scalp(actor,cast)
    fit_pockets(actor,cast,out/'Tomas_JacketPockets.json')
    hair.set_binding_asset(None)
    hair.set_hair_length_scale_enable(True)
    hair.set_hair_length_scale(.69)
    settings=hair.get_editor_property('simulation_settings')
    settings.set_editor_property('override_settings',True)
    solver=settings.get_editor_property('solver_settings')
    solver.set_editor_property('enable_simulation',False)
    settings.set_editor_property('solver_settings',solver)
    hair.set_editor_property('simulation_settings',settings)

def make_bald(passenger,seq,name):
    sys.path.insert(0,str(here))
    from bench_wardrobe import expose_scalp
    expose_scalp(passenger,cast,name)
    for actor in A.get_all_level_actors():
        if isinstance(actor,u.GroomActor) and actor.get_attach_parent_actor()==passenger:
            component=actor.get_component_by_class(u.GroomComponent)
            for item in (component,actor):
                for binding in seq.get_bindings():
                    if item in seq.locate_bound_objects(binding,world()):
                        binding.remove()
            A.destroy_actor(actor)

def stage():
    assert L.load_level(dest+'/L_OpeningDream_AzureGate');seq=u.load_asset(dest+'/LS_OpeningDream_AzureGate')
    def binding(o):
        return next((b for b in seq.get_bindings() if o in seq.locate_bound_objects(b,world())),None) or seq.add_possessable(o)
    people=[a for a in A.get_all_level_actors() if a.get_actor_label().startswith('Off shift |') or a.get_actor_label()=='Waiting for the outer local']
    clips={name:wait(name) for name in ('Harlan','Ivo','Tomas','Commuter')}
    assets={name:groom_assets(name) for name in ('Harlan','Tomas','Commuter')}
    by={a.get_actor_label():a for a in A.get_all_level_actors()}
    for a in people:
        n=a.get_actor_label();name=n.split(' | ')[1] if '|' in n else 'Commuter'
        clip=clips[name];x=int(a.get_actor_location().x);sk=a.skeletal_mesh_component
        sk.set_forced_lod(1);sk.set_editor_property('visibility_based_anim_tick_option',u.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES);sk.set_editor_property('enable_update_rate_optimizations',False)
        ab=binding(a)
        tr=next((t for t in ab.get_tracks() if isinstance(t,u.MovieSceneSkeletalAnimationTrack)),None) or ab.add_track(u.MovieSceneSkeletalAnimationTrack)
        secs=tr.get_sections()
        s=secs[0] if secs else tr.add_section();s.set_range(0,1992);p=s.params;p.animation=clip
        if name=='Commuter' and x<0:p.first_loop_start_frame_offset=u.FrameNumber(24000)
        s.params=p
        if name=='Ivo':
            make_bald(a,seq,name)
            continue
        g,mat,ca=assets[name]
        label=f'Azure Gate | {name} strands {x}'
        ga=by.get(label) or A.spawn_actor_from_class(u.GroomActor,a.get_actor_location());ga.set_actor_label(label);ga.set_folder_path('Azure Gate / Passengers')
        bone='J_Bip_C_Head' if name=='Commuter' else 'Bip01-Head'
        attach_hair(ga,sk,name,bone)
        gc=ga.get_component_by_class(u.GroomComponent);gc.set_groom_asset(g);gc.set_material(0,mat);gc.set_groom_cache(ca);gc.set_editor_property('bounds_scale',1.28)
        if name=='Tomas':
            dress_tomas(a,gc)
        gb=binding(ga);cb=binding(gc);cb.set_parent(gb)
        tr=next((t for t in cb.get_tracks() if isinstance(t,u.MovieSceneGroomCacheTrack)),None) or cb.add_track(u.MovieSceneGroomCacheTrack)
        secs=tr.get_sections();s=secs[0] if secs else tr.add_section();p=s.get_editor_property('params');p.set_editor_property('groom_cache',ca);s.set_editor_property('params',p);s.set_range(0,1992)
        print('PASSENGER',name,x,g.get_editor_property('hair_groups_info')[0].get_editor_property('num_curves'))
    assert len(people)==5;assert all(seq.locate_bound_objects(b,world()) for b in seq.get_bindings())
    save(seq);assert L.save_current_level();print('EX47 SUCCESS')
if __name__=='__main__':stage()
