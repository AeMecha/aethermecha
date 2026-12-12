"""Run with UnrealEditor-Cmd -run=pythonscript -script=<absolute path>."""
import unreal as u, json, os
from pathlib import Path

R = Path(__file__).resolve().parents[1]
dst = '/Game/AetherMecha/Characters/Ryder'
mt = dst + '/Materials'
td = dst + '/Textures'
E = u.EditorAssetLibrary
L = u.MaterialEditingLibrary
tools = u.AssetToolsHelpers.get_asset_tools()


def load(path):
    return E.load_asset(path) if E.does_asset_exist(path) else None


def asset(name, folder, cls, factory):
    return load(folder + '/' + name) or tools.create_asset(name, folder, cls, factory())


def import_file(path, name, directory, opts=None):
    t = u.AssetImportTask()
    t.filename = str(path)
    t.destination_path = directory
    t.destination_name = name
    t.automated = True
    t.replace_existing = True
    t.save = True
    if opts: t.options = opts
    tools.import_asset_tasks([t])
    a = load(directory + '/' + name)
    if not a: raise RuntimeError(f'Import failed for {path}: {t.imported_object_paths}')
    return a


for folder in [dst, mt, td]:
    E.make_directory(folder)
u.SystemLibrary.execute_console_command(None, 'Interchange.FeatureFlags.Import.FBX 0')
desc = json.loads((R / 'Textures/Materials.json').read_text())
tex = {}
for p in sorted((R / 'Textures').glob('*.png')):
    n = 'T_Ryder_' + p.stem
    tex[p.stem] = import_file(p, n, td)
    if p.stem.endswith('_Normal'):
        normal = tex[p.stem]
        normal.set_editor_property('compression_settings',
                                   u.TextureCompressionSettings.TC_NORMALMAP)
        normal.set_editor_property('srgb', False)
        normal.set_editor_property('flip_green_channel', True)
        E.save_loaded_asset(normal, False)
ui = u.FbxImportUI()
for key, val in dict(automated_import_should_detect_type=False,
                     mesh_type_to_import=u.FBXImportType.FBXIT_SKELETAL_MESH,
                     import_as_skeletal=True,
                     import_mesh=True,
                     import_animations=False,
                     import_materials=False,
                     import_textures=False,
                     create_physics_asset=False).items():
    ui.set_editor_property(key, val)
sk = load(dst + '/SK_Ryder_Skeleton')
if sk: ui.skeleton = sk
d = ui.skeletal_mesh_import_data
d.set_editor_property('import_morph_targets', True)
d.set_editor_property('normal_import_method', u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
d.set_editor_property('threshold_position', .00001)
d.set_editor_property('morph_threshold_position', .00001)
mesh = import_file(R / 'Exports/SK_Ryder.fbx', 'SK_Ryder', dst, ui)
sk = mesh.get_editor_property('skeleton')
if not sk:
    factory = u.SkeletonFactory()
    factory.set_editor_property('target_skeletal_mesh', mesh)
    sk = tools.create_asset('SK_Ryder_Skeleton', dst, u.Skeleton, factory)
    mesh.set_editor_property('skeleton', sk)
assert sk is not None
E.save_loaded_asset(sk, False)
print('Ryder_SKELETON', sk.get_path_name())
white = E.load_asset('/Engine/EngineResources/WhiteSquareTexture')


def master(kind):
    name = 'M_Ryder_' + kind
    m = asset(name, mt, u.Material, u.MaterialFactoryNew)
    L.delete_all_material_expressions(m)
    m.set_editor_property('two_sided', True)
    m.set_editor_property('used_with_skeletal_mesh', True)
    m.set_editor_property('used_with_morph_targets', True)
    if kind == 'Cutout':
        m.set_editor_property('blend_mode', u.BlendMode.BLEND_MASKED)
        m.set_editor_property('opacity_mask_clip_value', .4)

    def expr(cls, x, y, **attrs):
        q = L.create_material_expression(m, cls, x, y)
        for k, v in attrs.items():
            q.set_editor_property(k, v)
        return q

    def param(n, v, x, y):
        return expr(u.MaterialExpressionScalarParameter, x, y, parameter_name=n, default_value=v)

    def sample(n, t, x, y):
        return expr(u.MaterialExpressionTextureSampleParameter2D, x, y, parameter_name=n, texture=t)

    def mul(a, ao, b, bo, x, y):
        q = expr(u.MaterialExpressionMultiply, x, y)
        assert L.connect_material_expressions(a, ao, q, 'A') and L.connect_material_expressions(
            b, bo, q, 'B')
        return q

    def conn(q, output, prop):
        assert L.connect_material_property(q, output, prop)

    P = u.MaterialProperty
    s = sample('Surface', white, -760, 0)
    tint = expr(u.MaterialExpressionVectorParameter,
                -760,
                250,
                parameter_name='Tint',
                default_value=u.LinearColor(1, 1, 1, 1))
    conn(mul(s, 'RGB', tint, '', -350, 80), '', P.MP_BASE_COLOR)
    glow=mul(s,'RGB',param('Glow',0.,-750,540),'',-260,550)
    conn(glow,'',P.MP_EMISSIVE_COLOR)
    conn(param('Roughness', .6, -360, 285), '', P.MP_ROUGHNESS)
    conn(param('Metallic', 0, -360, 380), '', P.MP_METALLIC)
    conn(param('Specular', .5, -360, 460), '', P.MP_SPECULAR)
    if kind == 'Cutout': conn(s, 'A', P.MP_OPACITY_MASK)
    if kind == 'Lens':
        m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
        m.set_editor_property('translucency_lighting_mode',u.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
        conn(param('OpticalDensity',.34,-350,490),'',P.MP_OPACITY)
    default_normal = tex['Shell_Normal']
    assert default_normal
    normal = expr(u.MaterialExpressionTextureSampleParameter2D,
                  -760,
                  690,
                  parameter_name='FiberNormal',
                  texture=default_normal,
                  sampler_type=u.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    intensity = param('NormalStrength', .62, -760, 880)
    flat = expr(u.MaterialExpressionConstant3Vector, -765, 1030, constant=u.LinearColor(0, 0, 1, 1))
    blend = expr(u.MaterialExpressionLinearInterpolate, -330, 800)
    for src, pin, binding in [(normal, 'RGB', 'B'), (intensity, '', 'Alpha'), (flat, '', 'A')]:
        assert L.connect_material_expressions(src, pin, blend, binding)
    conn(blend, '', P.MP_NORMAL)
    L.recompile_material(m)
    E.save_loaded_asset(m, False)
    return m


masters = {k: master(k) for k in ('Surface', 'Cutout','Lens')}
slots = mesh.get_editor_property('materials')
for i, slot in enumerate(slots):
    key = str(slot.get_editor_property('material_slot_name')).removeprefix('Ryder_')
    settings = desc[key]
    kind = 'Lens' if key=='Lens' else 'Cutout' if settings['alpha'] else 'Surface'
    mi = asset('MI_Ryder_' + key, mt, u.MaterialInstanceConstant,
               u.MaterialInstanceConstantFactoryNew)
    L.set_material_instance_parent(mi, masters[kind])
    L.set_material_instance_scalar_parameter_value(mi,'Glow',2. if settings.get('em') else 0.)
    for n, val in [('Roughness', settings['rough']), ('Metallic', settings['metal']),
                   ('Specular', settings['spec'])]:
        L.set_material_instance_scalar_parameter_value(mi, n, val)
    L.set_material_instance_vector_parameter_value(mi, 'Tint', u.LinearColor(*settings['color'], 1))
    L.set_material_instance_texture_parameter_value(mi, 'Surface', tex[settings['texture']])
    L.set_material_instance_scalar_parameter_value(mi, 'NormalStrength',
                                                   .62 if settings['normal'] else 0.)
    if settings['normal']:
        L.set_material_instance_texture_parameter_value(mi, 'FiberNormal', tex[settings['normal']])
    L.update_material_instance(mi)
    E.save_loaded_asset(mi, False)
    slot.material_interface = mi
    slots[i] = slot
mesh.set_editor_property('materials', slots)
E.save_loaded_asset(mesh, False)
E.save_directory(dst, False, True)
print('Ryder_IMPORT_COMPLETE', mesh.get_path_name(), len(slots))
