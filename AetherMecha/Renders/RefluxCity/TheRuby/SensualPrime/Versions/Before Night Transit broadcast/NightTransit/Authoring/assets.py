from pathlib import Path
import struct,gzip,json
import unreal as u
here=Path(__file__).resolve().parent
src=here.parent/'Source'
B='/Game/AetherMecha/Cinematics/RefluxCity/NightTransit'
dream='/Game/AetherMecha/Environments/RefluxCity/OpeningDream'
cast='/Game/AetherMecha/Cinematics/RefluxCity/SensualPrime/HandoffCast'
tools=u.AssetToolsHelpers.get_asset_tools();E=u.EditorAssetLibrary;M=u.MaterialEditingLibrary
def load(p):
    a=E.load_asset(p)
    assert a,p
    return a
def new(name,cls,fac):
    p=B+'/'+name
    return load(p) if E.does_asset_exist(p) else tools.create_asset(name,B,cls,fac)
def save(a):assert E.save_loaded_asset(a,False)
def imp(file,name,options=None):
    p=B+'/'+name
    t=u.AssetImportTask();t.filename=str(src/file);t.destination_path=B;t.destination_name=name;t.automated=t.replace_existing=t.save=True
    if options:t.options=options
    tools.import_asset_tasks([t]);return load(p)
def build():
    w=imp('X999_NightTransit.wav','SW_X999_NightTransit')
    w.set_sound_asset_compression_type(u.SoundAssetCompressionType.PCM);w.set_editor_property('loading_behavior',u.SoundWaveLoadingBehavior.FORCE_INLINE)
    assert abs(w.duration-30)<1e-5;save(w)
    tex=imp('T_LockNineSignal.png','T_LockNineSignal');tex.set_editor_property('never_stream',True);save(tex)
    board=new('M_NoSignal',u.Material,u.MaterialFactoryNew());M.delete_all_material_expressions(board)
    node=M.create_material_expression(board,u.MaterialExpressionTextureSample);node.texture=tex
    mul=M.create_material_expression(board,u.MaterialExpressionMultiply);mul.set_editor_property('const_b',1.85)
    M.connect_material_expressions(node,'RGB',mul,'A');M.connect_material_property(mul,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
    M.connect_material_property(node,'RGB',u.MaterialProperty.MP_BASE_COLOR);M.recompile_material(board);save(board)
    glass=new('M_NightCarWindow',u.Material,u.MaterialFactoryNew());M.delete_all_material_expressions(glass)
    glass.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT);glass.set_editor_property('two_sided',True)
    glass.set_editor_property('translucency_lighting_mode',u.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
    def constant(rgb,pin):
        n=M.create_material_expression(glass,u.MaterialExpressionConstant3Vector if isinstance(rgb,tuple) else u.MaterialExpressionConstant)
        if isinstance(rgb,tuple):n.constant=u.LinearColor(*rgb,1)
        else:n.r=rgb
        M.connect_material_property(n,'',pin)
    P=u.MaterialProperty
    constant((.077,.14,.165),P.MP_BASE_COLOR);constant(.14,P.MP_ROUGHNESS);constant(.65,P.MP_SPECULAR)
    fresnel=M.create_material_expression(glass,u.MaterialExpressionFresnel);fresnel.set_editor_property('exponent',3.35)
    lerp=M.create_material_expression(glass,u.MaterialExpressionLinearInterpolate);lerp.set_editor_property('const_a',.055);lerp.set_editor_property('const_b',.31)
    M.connect_material_expressions(fresnel,'',lerp,'Alpha');M.connect_material_property(lerp,'',P.MP_OPACITY)
    M.recompile_material(glass);save(glass)
    u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
    opt=u.FbxImportUI()
    for k,v in dict(automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH,import_mesh=True,import_as_skeletal=False,import_materials=False,import_textures=False).items():opt.set_editor_property(k,v)
    opt.static_mesh_import_data.combine_meshes=True;opt.static_mesh_import_data.auto_generate_collision=False
    mesh=imp('SM_NightCar.fbx','SM_NightCar',opt)
    slots=list(mesh.static_materials)
    for slot in slots:
        name=str(slot.get_editor_property('imported_material_slot_name'))
        slot.material_interface=glass if name=='Window' else load(dream+'/Materials/M_'+name)
    mesh.static_materials=slots;save(mesh)
    jay=load(cast+'/SK_Jay_FlightBomber')
    fac=u.AnimSequenceFactory();fac.target_skeleton=jay.skeleton
    take=new('A_Jay_NightWindow',u.AnimSequence,fac);c=take.controller
    c.open_bracket('Passenger notices the signal',False);c.remove_all_bone_tracks(False)
    c.set_frame_rate(u.FrameRate(120,1),False);c.set_number_of_frames(u.FrameNumber(120),False);c.set_frame_rate(u.FrameRate(24,1),False);c.set_number_of_frames(u.FrameNumber(720),False)
    with gzip.open(src/'Jay_Transit.motion.gz','rb') as fd:
        h=json.loads(fd.read(struct.unpack('<I',fd.read(4))[0]))
        for bone in h['bones']:
            vals=list(struct.iter_unpack('<7f',fd.read(28*h['frames'])));c.add_bone_curve(bone,False)
            assert c.set_bone_track_keys(bone,[u.Vector(*v[:3]) for v in vals],[u.Quat(*v[3:]) for v in vals],[u.Vector(1,1,1)]*len(vals),False),bone
    for suffix,keys in h['curves'].items():
        target='Fcl_EYE_Close' if suffix=='Blink' else 'Fcl_BRW_Sorrow'
        name=next((str(n) for n in jay.get_all_morph_target_names() if str(n).endswith(target)),None)
        if name is None:
            assert suffix!='Blink'
            continue
        ident=u.AnimationCurveIdentifier();ident.set_curve_identifier(name,u.RawCurveTrackTypes.RCT_FLOAT)
        if not u.AnimationLibrary.does_curve_exist(take,name,u.RawCurveTrackTypes.RCT_FLOAT):c.add_curve(ident,4,False)
        c.set_curve_keys(ident,[u.RichCurveKey(time=t,value=v,interp_mode=u.RichCurveInterpMode.RCIM_LINEAR) for t,v in keys],False)
    c.close_bracket(False);save(take)

