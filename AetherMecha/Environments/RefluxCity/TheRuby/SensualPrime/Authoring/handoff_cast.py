"""Fit the four handoff performers to the existing cameras, performances and lighting."""
import json,gzip,struct
from pathlib import Path
import unreal as u
E=u.EditorAssetLibrary;M=u.MaterialEditingLibrary;tools=u.AssetToolsHelpers.get_asset_tools()
L=u.get_editor_subsystem(u.LevelEditorSubsystem);A=u.get_editor_subsystem(u.EditorActorSubsystem);UE=u.get_editor_subsystem(u.UnrealEditorSubsystem)
root='/Game/AetherMecha/Cinematics/RefluxCity/';d=root+'SensualPrime/HandoffCast';dream='/Game/AetherMecha/Environments/RefluxCity/OpeningDream/'
src=Path(__file__).resolve().parents[1]/'Source/HandoffCast'
def load(p):
    v=u.load_asset(p);assert v,p;return v
def save(o):assert E.save_loaded_asset(o,False)
def dup(o,n):
    path=d+'/'+n
    return load(path) if E.does_asset_exist(path) else E.duplicate_asset(o.get_path_name(),path)
def imp(file,name,opts=None):
    t=u.AssetImportTask();t.filename=str(file);t.destination_path=d;t.destination_name=name;t.replace_existing=True;t.automated=True;t.save=True
    if opts:t.options=opts
    tools.import_asset_tasks([t]);return load(d+'/'+name)
def tint(mi,rgb):M.set_material_instance_vector_parameter_value(mi,'Tint',u.LinearColor(*rgb,1))
def lens():
    name='M_Al_RxGlass';path=d+'/'+name
    if E.does_asset_exist(path):return load(path)
    m=tools.create_asset(name,d,u.Material,u.MaterialFactoryNew());m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT);m.set_editor_property('two_sided',True);m.set_editor_property('used_with_skeletal_mesh',True)
    m.set_editor_property('translucency_lighting_mode',u.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
    p=u.MaterialProperty
    for prop,val in [(p.MP_BASE_COLOR,(.07,.09,.095)),(p.MP_ROUGHNESS,.11),(p.MP_SPECULAR,.52),(p.MP_OPACITY,.095)]:
        if isinstance(val,tuple):
            ex=M.create_material_expression(m,u.MaterialExpressionConstant3Vector);ex.constant=u.LinearColor(*val,1)
        else:
            ex=M.create_material_expression(m,u.MaterialExpressionConstant);ex.set_editor_property('r',val)
        assert M.connect_material_property(ex,'',prop)
    M.recompile_material(m);save(m);return m
def build_character(n):
    previous=load('/Game/AetherMecha/Characters/'+n+'/SK_'+n)
    ui=u.FbxImportUI()
    for k,v in dict(automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_SKELETAL_MESH,import_as_skeletal=True,import_mesh=True,import_animations=False,import_materials=False,import_textures=False,create_physics_asset=False,skeleton=previous.skeleton).items():ui.set_editor_property(k,v)
    impdata=ui.skeletal_mesh_import_data;impdata.set_editor_property('import_morph_targets',True);impdata.set_editor_property('normal_import_method',u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
    impdata.set_editor_property('threshold_position',.00001);impdata.set_editor_property('morph_threshold_position',.00001)
    mesh=imp(src/('SK_'+n+'_Handoff.fbx'),'SK_'+n+'_Handoff',ui)
    assert mesh.skeleton==previous.skeleton
    wanted=set(map(str,previous.get_all_morph_target_names()));got=set(map(str,mesh.get_all_morph_target_names()))
    assert wanted<=got,(n,sorted(wanted-got)[:8])
    old={str(a.material_slot_name):a.material_interface for a in previous.materials};slots=list(mesh.materials)
    for i,slot in enumerate(slots):
        k=str(slot.material_slot_name);k=k.split('.')[-1] if '.' in k else k
        if k=='Al_Lens':mat=lens()
        else:
            mat=old[k];key=k.split('_',1)[1];f=src/(n+'_'+key+'.png')
            if f.is_file() or key in ('CropFiber','BeardFiber','Brows','Skin','Coverall','Shell','ClubShell','Lapel','Acetate'):
                mat=dup(mat,'MI_'+k+'_Handoff')
                if f.is_file():
                    tex=imp(f,'T_'+k+'_Handoff');M.set_material_instance_texture_parameter_value(mat,'Surface',tex)
                    M.set_material_instance_scalar_parameter_value(mat,'Roughness',.56 if key=='Face' else .70)
                colors={'CropFiber':(.77,.73,.72),'BeardFiber':(.65,.56,.49),'Brows':(.64,.56,.50),'Skin':(.89,.81,.77),'Shell':(.68,.57,.54),'ClubShell':(.65,.66,.68),'Lapel':(.66,.46,.48),'Acetate':(.34,.38,.39),'Coverall':(.62,.63,.64)}
                if key in colors:tint(mat,colors[key])
                M.update_material_instance(mat);save(mat)
        slot.material_interface=mat;slot.material_slot_name=k;slots[i]=slot
    mesh.materials=slots;save(mesh);return mesh
def build_dress():
    old=load('/Game/AetherMecha/Characters/Lhaeira/SK_Lhaeira')
    u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
    ui=u.FbxImportUI()
    for key,value in dict(automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_SKELETAL_MESH,
            import_as_skeletal=True,import_mesh=True,import_animations=False,import_materials=False,import_textures=False,
            create_physics_asset=False,skeleton=old.skeleton).items():ui.set_editor_property(key,value)
    data=ui.skeletal_mesh_import_data;data.set_editor_property('import_morph_targets',True)
    data.set_editor_property('normal_import_method',u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
    for key in ('morph_threshold_position','threshold_position'):data.set_editor_property(key,.00001)
    mesh=imp(src/'SK_Lhaeira_Dance.fbx','SK_Lhaeira_Dance',ui)
    assert mesh.skeleton==old.skeleton
    assert set(mesh.get_all_morph_target_names())==set(old.get_all_morph_target_names())
    materials={str(s.material_slot_name):s.material_interface for s in old.materials}
    slots=list(mesh.materials)
    assert set(materials)=={str(s.material_slot_name) for s in slots}
    for slot in slots:slot.material_interface=materials[str(slot.material_slot_name)]
    mesh.materials=slots;save(mesh)

def fit_dress(actor):
    sk=actor.skeletal_mesh_component
    # The projection uses a separate material on each slot. Keep them by name
    # even if a mesh importer reorders sections.
    slots={str(n):sk.get_material(i) for i,n in enumerate(sk.get_material_slot_names())}
    sk.set_skeletal_mesh_asset(load(d+'/SK_Lhaeira_Dance'))
    for i,n in enumerate(sk.get_material_slot_names()):sk.set_material(i,slots[str(n)])
def dress(actor,n,seq):
    sk=actor.skeletal_mesh_component;mesh=load(d+'/SK_'+n+'_Handoff')
    sk.set_skeletal_mesh_asset(mesh);sk.set_editor_property('override_materials',[]);sk.set_forced_lod(1)
    original='A_Al_Office' if n=='Al' else 'A_Chuck_OnMic'
    performance=load(d+'/'+original+'_Portrait')
    tracks=bind(seq,actor).find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack)
    changed=0
    for tr in tracks:
        for section in tr.get_sections():
            p=section.params
            if p.animation and p.animation.get_name() in (original,original+'_Portrait'):
                p.animation=performance;section.params=p;changed+=1
    assert changed,(actor.get_actor_label(),original)
def bind(seq,obj):
    return next((b for b in seq.get_bindings() if obj in seq.locate_bound_objects(b,UE.get_editor_world())),None) or seq.add_possessable(obj)
def groom(actor,seq,label,asset,pigment,cache,fit,sections,visibility=None):
    sk=actor.skeletal_mesh_component
    g=next((a for a in A.get_all_level_actors() if a.get_actor_label()==label),None) or A.spawn_actor_from_class(u.GroomActor,actor.get_actor_location())
    g.set_actor_label(label);g.set_folder_path('Handoff / Hair')
    gc=g.get_component_by_class(u.GroomComponent);gc.set_mobility(u.ComponentMobility.MOVABLE)
    head=u.AnimPoseExtensions.get_bone_pose(u.AnimPoseExtensions.get_reference_pose(sk.skeletal_mesh_asset.skeleton),'J_Bip_C_Head',u.AnimPoseSpaces.WORLD)
    snap=u.AttachmentRule.SNAP_TO_TARGET;g.attach_to_component(sk,'J_Bip_C_Head',snap,snap,snap,False)
    g.set_actor_relative_transform(u.MathLibrary.compose_transforms(fit,u.MathLibrary.invert_transform(head)),False,True)
    gc.set_binding_asset(None);gc.set_groom_asset(load(asset));gc.set_material(0,pigment);gc.set_groom_cache(cache)
    gc.set_editor_property('bounds_scale',1.65);gc.set_editor_property('lighting_channels',sk.get_editor_property('lighting_channels'))
    sim=gc.get_editor_property('simulation_settings');sim.set_editor_property('override_settings',True);solver=sim.get_editor_property('solver_settings');solver.set_editor_property('enable_simulation',False);sim.set_editor_property('solver_settings',solver);gc.set_editor_property('simulation_settings',sim)
    gb=bind(seq,g)
    cb=next((b for b in gb.get_child_possessables() if gc in seq.locate_bound_objects(b,UE.get_editor_world())),None)
    if cb is None:
        cb=seq.add_possessable(gc);cb.set_parent(gb)
    for track in list(cb.get_tracks()):
        if isinstance(track,u.MovieSceneGroomCacheTrack):cb.remove_track(track)
    tr=cb.add_track(u.MovieSceneGroomCacheTrack)
    for lo,hi,speed,offset in sections:
        sec=tr.add_section();p=sec.get_editor_property('params');p.set_editor_property('groom_cache',cache);p.set_editor_property('play_rate',speed);p.set_editor_property('first_loop_start_frame_offset',u.FrameNumber(offset));sec.set_editor_property('params',p);sec.set_range(lo,hi)
    if visibility is not None:
        for tr in list(gb.get_tracks()):
            if isinstance(tr,u.MovieSceneVisibilityTrack):gb.remove_track(tr)
        sec=gb.add_track(u.MovieSceneVisibilityTrack).add_section();sec.set_range(0,seq.get_playback_end());ch=sec.get_all_channels()[0];ch.set_default(False)
        for f,val in visibility:ch.add_key(u.FrameNumber(f),val)
    return gc
def assign(sk,slot,mat):
    i=sk.get_material_index(slot);assert i>=0,slot;sk.set_material(i,mat)
def update_scene(which):
    office=which=='office';folder=root+('AlOffice' if office else 'SensualPrime')
    level=folder+('/L_TheRuby_ServiceCall' if office else '/L_TheRuby_SensualPrime')
    assert L.load_level(level);seq=load(folder+'/Edit/'+('LS_TheRuby_ServiceCall' if office else 'LS_SensualPrime'));end=seq.get_playback_end()
    by={a.get_actor_label():a for a in A.get_all_level_actors()}
    if office:
        from field_jacket_unreal import fit_staff_canvas
        dress(by['Al | maintenance chief'],'Al',seq)
        fit_staff_canvas(by['Al | maintenance chief'])
    else:
        chuck=by['Chuck | owner on the microphone']
        dress(chuck,'Chuck',seq)
        vt=bind(seq,chuck).find_tracks_by_type(u.MovieSceneVisibilityTrack)[0]
        channel=vt.get_sections()[0].get_all_channels()[0]
        mic_visibility=[(k.get_time().frame_number.value,k.get_value()) for k in channel.get_keys()]
        assert any(v for _,v in mic_visibility) and not mic_visibility[-1][1]
        for part in ('Pepper','Silver'):
            groom(chuck,seq,'Chuck | swept '+part.lower(),d+'/GR_Chuck_MicCrop'+part,
                  load(d+'/M_Chuck_'+part+'Strands'),load(d+'/Chuck_'+part+'MicBreeze_strands_cache'),
                  u.Transform(),[(0,end,1.,0)],mic_visibility)
    from field_jacket_unreal import fit_field_jacket
    jay=by['Jay - projector technician'];fit_field_jacket(jay);fit=u.Transform();fit.scale3d=u.Vector(.89,.885,.935);fit.translation=u.Vector(0,.10,9.88)
    groom(jay,seq,'Jay | fibers beneath the watch cap',d+'/GR_Jay_CapTuck',load(d+'/M_Jay_IndoorFibers'),load(d+'/Jay_CapTuckMotion_strands_cache'),fit,[(0,end,1.,0)])
    for name in ('JayRef_Hair','JayRef_Lock'):assign(jay.skeletal_mesh_component,name,load(dream+'Grooms/CloudWind/M_CloudCardMask'))
    if not office:
        lamp=load(dream+'ForestSilk/M_Lhaeira_Silk')
        red=dup(lamp,'M_Lhaeira_RubyFibers')
        em=M.get_material_property_input_node(red,u.MaterialProperty.MP_EMISSIVE_COLOR)
        if not em:
            em=M.create_material_expression(red,u.MaterialExpressionConstant3Vector);em.constant=u.LinearColor(.40,.009,.011,1);M.connect_material_property(em,'',u.MaterialProperty.MP_EMISSIVE_COLOR);M.recompile_material(red);save(red)
        for tag,name in [('fire','Lhaeira | beyond the fire'),('return','Lhaeira | red projector return')]:
            a=by[name];fit_dress(a);v=bind(seq,a);vis=None
            if tag=='return':
                vt=next(t for t in v.get_tracks() if isinstance(t,u.MovieSceneVisibilityTrack));keys=vt.get_sections()[0].get_all_channels()[0].get_keys()
                vis=[(k.get_time().frame_number.value,k.get_value()) for k in keys]
                assert any(on for _,on in vis),vis
            # Use the body's phrase boundaries, repetitions and offset into the take,
            # including the projector's mid-phrase entrance.
            sections=[]
            for anim in v.find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack):
                for body in anim.get_sections():
                    p=body.params
                    if p.animation and p.animation.get_name()=='A_FireDance':
                        rate=u.MovieSceneTimeWarpExtensions.conv_time_warp_variant_to_play_rate(p.play_rate)
                        sections.append((body.get_start_frame(),body.get_end_frame(),rate,p.first_loop_start_frame_offset.value))
            assert sections,tag
            for part,asset,cache in [('mantle','GR_Lhaeira_RubyMantle','Lhaeira_RubyMantleFlow'),('fringe','GR_Lhaeira_RubyWisps','Lhaeira_RubyWispFlow')]:
                groom(a,seq,'Lhaeira | '+tag+' '+part,d+'/'+asset,red if tag=='return' else lamp,load(d+'/'+cache+'_strands_cache'),u.Transform(),sections,vis)
            for slot in ('LH_Hair','LH_GarnetHair'):assign(a.skeletal_mesh_component,slot,load(dream+'ForestSilk/M_Lhaeira_RootBacking'))
    save(seq);assert L.save_current_level()
def update_walk():
    path=root+'AlOffice/Performance/A_Jay_ServiceCall';clip=load(path);c=clip.controller;fp=src.parents[2]/'AlOffice/Source/Arrival/Arrival.motion.gz'
    with gzip.open(fp,'rb') as f:
        h=json.loads(f.read(struct.unpack('<I',f.read(4))[0]));N=h['frames'];c.open_bracket('Soften the approach to the office',False)
        for bone in h['bones']:
            vals=list(struct.iter_unpack('<7f',f.read(28*N)))
            assert c.set_bone_track_keys(bone,[u.Vector(*r[:3]) for r in vals],[u.Quat(*r[3:]) for r in vals],[u.Vector(1,1,1)]*len(vals),False)
        c.close_bracket(False)
    save(clip)
if __name__=='__main__':
    E.make_directory(d)
    for n in ('Al','Chuck'):build_character(n)
    import sys
    sys.path.insert(0,str(Path(__file__).parent))
    from field_jacket_unreal import build_field_jacket,build_flight_bomber,build_staff_canvas
    if not E.does_asset_exist(d+'/M_JayField_Workcloth'):build_field_jacket()
    build_staff_canvas();build_flight_bomber()
    build_dress()
    from handoff_performance import build
    build()
    update_walk()
    for part in ('office','club'):update_scene(part)
    print('EX47 SUCCESS')
