from pathlib import Path
import unreal as u

D = Path(__file__).resolve().parents[1]
W = D / 'Source/Woodland'
base = '/Game/AetherMecha/Environments/Nightwood'
E = u.EditorAssetLibrary
L = u.MaterialEditingLibrary
tools = u.AssetToolsHelpers.get_asset_tools()
world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()


def exists(path):
    return E.load_asset(path) if E.does_asset_exist(path) else None


def new(n, folder, cls, fac):
    return exists(folder + '/' + n) or tools.create_asset(n, folder, cls, fac())


def imported(p, n, folder, opts=None, replace=False):
    asset = exists(folder + '/' + n)
    if asset and not replace: return asset
    task = u.AssetImportTask()
    task.filename = str(p)
    task.destination_path = folder
    task.destination_name = n
    task.automated = True
    task.save = True
    task.replace_existing = replace
    if opts: task.options = opts
    tools.import_asset_tasks([task])
    asset = exists(folder + '/' + n)
    assert asset, (p, n)
    return asset


u.SystemLibrary.execute_console_command(world, 'Interchange.FeatureFlags.Import.FBX 0')
td = base + '/Textures'
md = base + '/Materials'
geo = base + '/Meshes'
textures = {}
for name in [
        'Bark', 'Bark_N', 'LeafLitter', 'LeafLitter_N', 'Fern', 'Fern_N', 'Stone', 'Stone_N',
        'Deadwood', 'Deadwood_N', 'Spruce', 'Flat_N', 'IslandLeaf', 'NightwoodLeafNormal',
        'FirSpray', 'FirNormal', 'IslandTrunk', 'IslandTrunk_N', 'IslandBranch', 'IslandBranch_N'
]:
    p = next(W.glob(name + '.*'))
    tex = imported(p, 'T_NW_' + name, td)
    if name.endswith(('_N', 'Normal')):
        tex.set_editor_property('srgb', False)
        tex.set_editor_property('compression_settings', u.TextureCompressionSettings.TC_NORMALMAP)
        E.save_loaded_asset(tex, False)
    textures[name] = tex
white = E.load_asset('/Engine/EngineResources/WhiteSquareTexture')
normal = textures['Flat_N']
assert white and normal


def make_master(mask):
    m = new('M_Woodland' + ('Leaf' if mask else 'Surface'), md, u.Material, u.MaterialFactoryNew)
    L.delete_all_material_expressions(m)
    m.set_editor_property('two_sided', True)
    if mask:
        m.set_editor_property('blend_mode', u.BlendMode.BLEND_MASKED)
        m.set_editor_property('opacity_mask_clip_value', .33)

    def node(c, x, y, **opts):
        a = L.create_material_expression(m, c, x, y)
        for k, v in opts.items():
            a.set_editor_property(k, v)
        return a

    tex = node(u.MaterialExpressionTextureSampleParameter2D,
               -750,
               0,
               parameter_name='Albedo',
               texture=white)
    tint = node(u.MaterialExpressionVectorParameter,
                -750,
                245,
                parameter_name='Tint',
                default_value=u.LinearColor(1, 1, 1, 1))
    mul = node(u.MaterialExpressionMultiply, -370, 0)
    L.connect_material_expressions(tex, 'RGB', mul, 'A')
    L.connect_material_expressions(tint, '', mul, 'B')
    L.connect_material_property(mul, '', u.MaterialProperty.MP_BASE_COLOR)
    nr = node(u.MaterialExpressionTextureSampleParameter2D,
              -750,
              495,
              parameter_name='Relief',
              texture=normal,
              sampler_type=u.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    L.connect_material_property(nr, 'RGB', u.MaterialProperty.MP_NORMAL)
    if mask: L.connect_material_property(tex, 'A', u.MaterialProperty.MP_OPACITY_MASK)
    rr = node(u.MaterialExpressionScalarParameter,
              -340,
              430,
              parameter_name='Roughness',
              default_value=.73)
    L.connect_material_property(rr, '', u.MaterialProperty.MP_ROUGHNESS)
    wave = node(u.MaterialExpressionCustom, -180, 810,
                code=Path(__file__).with_name('woodland_breeze.ush').read_text(),
                output_type=u.CustomMaterialOutputType.CMOT_FLOAT3)
    inputs = {'VertexPos': node(u.MaterialExpressionWorldPosition, -960, 780),
              'Base': node(u.MaterialExpressionActorPositionWS, -960, 880),
              'T': node(u.MaterialExpressionTime, -960, 980)}
    for j, (name, value) in enumerate([('Strength', 0.), ('FlexHeight', 120.),
                                        ('FlexRadius', 180.), ('Flutter', .32)]):
        inputs[name] = node(u.MaterialExpressionScalarParameter, -710, 1040+110*j,
                            parameter_name=name, default_value=value)
    pins = []
    for name in inputs:
        pin = u.CustomInput()
        pin.set_editor_property('input_name', name)
        pins.append(pin)
    wave.set_editor_property('inputs', pins)
    for name, source in inputs.items():
        assert L.connect_material_expressions(source, '', wave, name)
    assert L.connect_material_property(wave, '', u.MaterialProperty.MP_WORLD_POSITION_OFFSET)
    L.recompile_material(m)
    E.save_loaded_asset(m, False)
    return m


masters = [make_master(False), make_master(True)]
palette = {
    'Bark': ('Bark', (.70, .73, .73), .85),
    'Litter': ('LeafLitter', (.73, .76, .72), .82),
    'Spruce': ('Spruce', (.65, .72, .74), .77),
    'Ferns': ('Fern', (.62, .80, .74), .72),
    'Stone': ('Stone', (.71, .78, .77), .82),
    'Deadwood': ('Deadwood', (.65, .65, .69), .81),
    'LeafDeep': ('', (.026, .074, .039), .66),
    'LeafJade': ('', (.054, .14, .083), .68),
    'LeafSilver': ('', (.096, .155, .109), .61)
}
palette.update({
    'GladeDeep': ('IslandLeaf', (.42,.53,.52), .71),
    'GladeJade': ('IslandLeaf', (.61,.74,.67), .66),
    'GladeSilver': ('IslandLeaf', (.74,.83,.75), .64),
    'IslandLeaf': ('IslandLeaf', (.63,.74,.65), .68),
    'IslandTrunk': ('IslandTrunk', (.67,.68,.72), .84),
    'IslandBranch': ('IslandBranch', (.66,.69,.71), .83),
    'GladeBark': ('Bark', (.70,.73,.73), .85),
    'FirSpray': ('FirSpray', (.69,.78,.77), .77)})
breeze = {
    'GladeBark': (4.6, 290., 280., 0.), 'IslandTrunk': (4.6, 290., 280., 0.),
    'IslandBranch': (4.6, 290., 280., .03), 'Ferns': (2.35, 25., 21., .47),
    'FirSpray': (4.6, 290., 280., .38)}
for name in ('GladeDeep', 'GladeJade', 'GladeSilver', 'IslandLeaf'):
    breeze[name] = (4.6, 290., 280., .40)
mats = {}
for name, (tex, color, rough) in palette.items():
    m = new('MI_NW_' + name, md, u.MaterialInstanceConstant, u.MaterialInstanceConstantFactoryNew)
    L.set_material_instance_parent(m, masters[int(name in ('Spruce', 'Ferns', 'GladeDeep', 'GladeJade', 'GladeSilver', 'IslandLeaf', 'FirSpray'))])
    L.set_material_instance_vector_parameter_value(m, 'Tint', u.LinearColor(*color, 1))
    L.set_material_instance_scalar_parameter_value(m, 'Roughness', rough)
    if tex: L.set_material_instance_texture_parameter_value(m, 'Albedo', textures[tex])
    if tex + '_N' in textures:
        L.set_material_instance_texture_parameter_value(m, 'Relief', textures[tex + '_N'])
    for key, val in zip(('Strength', 'FlexHeight', 'FlexRadius', 'Flutter'), breeze.get(name, ())):
        L.set_material_instance_scalar_parameter_value(m, key, val)
    if tex in ('IslandLeaf', 'FirSpray'):
        L.set_material_instance_texture_parameter_value(m, 'Relief', textures[
            'NightwoodLeafNormal' if tex == 'IslandLeaf' else 'FirNormal'])
    L.update_material_instance(m)
    E.save_loaded_asset(m, False)
    mats[name] = m
ui = u.FbxImportUI()
for k, v in dict(automated_import_should_detect_type=False,
                 mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH,
                 import_mesh=True,
                 import_as_skeletal=False,
                 import_materials=False,
                 import_textures=False).items():
    ui.set_editor_property(k, v)
for k, v in dict(combine_meshes=True,
                 auto_generate_collision=False,
                 generate_lightmap_u_vs=False,
                 normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS).items():
    ui.static_mesh_import_data.set_editor_property(k, v)
for p in sorted((D / 'Source/Meshes').glob('*.fbx')):
    if p.stem.startswith('SM_NW_'):
        continue
    m = imported(p, p.stem, geo, ui, replace=p.stem.startswith('SM_Glade'))
    subs = m.get_editor_property('static_materials')
    for i, slot in enumerate(subs):
        key = str(slot.get_editor_property('material_slot_name')).split('.')[0]
        if key == 'Bark' and p.stem.startswith('SM_Glade'): key = 'GladeBark'
        m.set_material(i, mats[key])
    E.save_loaded_asset(m, False)
    print('WOOD', p.stem, m.get_bounding_box())
wav = imported(D / 'Source/TheDoorBeneathTheNight.wav', 'SW_TheDoorBeneathTheNight',
               base + '/Performance')
E.save_directory(base, False, True)
print('WOODLAND_IMPORTED')
