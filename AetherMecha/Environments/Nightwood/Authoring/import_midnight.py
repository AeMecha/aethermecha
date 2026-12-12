"""Create the midnight performance's reusable materials, skin overrides and practical FX."""
from pathlib import Path
import sys
import unreal as u

D = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(D / 'Authoring'))
import mouth_shading
B = '/Game/AetherMecha/Environments/Nightwood'
M = B + '/Materials'
E = u.EditorAssetLibrary
L = u.MaterialEditingLibrary
P = u.MaterialProperty
assets = u.AssetToolsHelpers.get_asset_tools()


def asset(name, folder, kind, factory):
    path = folder + '/' + name
    if E.does_asset_exist(path):
        return E.load_asset(path)
    return assets.create_asset(name, folder, kind, factory())


def import_file(path, folder, name, options=None):
    task = u.AssetImportTask()
    task.filename = str(path)
    task.destination_path = folder
    task.destination_name = name
    task.automated = True
    task.save = True
    task.replace_existing = True
    if options:
        task.options = options
    assets.import_asset_tasks([task])
    result = E.load_asset(folder + '/' + name)
    assert result, path
    return result


for slot, strength in [('Face', 26.), ('Body', 29.)]:
    mask = import_file(D / 'Source/Woodland' / ('Midnight' + slot + 'Veins.png'), B + '/Textures',
                       'T_NW_' + slot + 'Veins')
    instance = asset('MI_NW_Lhaeira' + slot, M, u.MaterialInstanceConstant,
                     u.MaterialInstanceConstantFactoryNew)
    L.set_material_instance_parent(
        instance, u.load_asset('/Game/AetherMecha/Characters/Lhaeira/Materials/MI_LH_' + slot))
    L.set_material_instance_texture_parameter_value(instance, 'Veins', mask)
    L.set_material_instance_scalar_parameter_value(instance, 'VeinIntensity', strength)
    L.update_material_instance(instance)
    E.save_loaded_asset(instance, False)

dental = asset('MI_NW_LhaeiraDentalSilver', M, u.MaterialInstanceConstant,
               u.MaterialInstanceConstantFactoryNew)
L.set_material_instance_parent(dental, u.load_asset('/Game/AetherMecha/Characters/Lhaeira/Materials/MI_LH_DentalSilver'))
# The small crowns catch a cool reflected light inside the otherwise deep mouth shadow.
L.set_material_instance_vector_parameter_value(dental, 'ReflectionFill', u.LinearColor(1.1,1.20,1.36,1))
L.set_material_instance_scalar_parameter_value(dental, 'Roughness', .265)
L.update_material_instance(dental)
assert E.save_loaded_asset(dental, False)

loam = asset('MI_NW_DampLoam', M, u.MaterialInstanceConstant, u.MaterialInstanceConstantFactoryNew)
L.set_material_instance_parent(loam, u.load_asset(M + '/MI_NW_Litter'))
L.set_material_instance_vector_parameter_value(loam, 'Tint', u.LinearColor(.31, .31, .38, 1))
L.set_material_instance_scalar_parameter_value(loam, 'Roughness', .71)
L.update_material_instance(loam)
E.save_loaded_asset(loam, False)


def create_shader(name, shading=None, blend=None):
    shader = asset('M_NW_' + name, M, u.Material, u.MaterialFactoryNew)
    L.delete_all_material_expressions(shader)
    shader.set_editor_property('shading_model', shading or u.MaterialShadingModel.MSM_UNLIT)
    shader.set_editor_property('blend_mode', blend or u.BlendMode.BLEND_OPAQUE)
    shader.set_editor_property('two_sided', False)
    return shader


def expression(shader, cls, x, y, **props):
    node = L.create_material_expression(shader, cls, x, y)
    for k, v in props.items():
        node.set_editor_property(k, v)
    return node


def color(shader, p, rgb):
    node = expression(shader,
                      u.MaterialExpressionConstant3Vector,
                      -340,
                      0,
                      constant=u.LinearColor(*rgb, 1))
    assert L.connect_material_property(node, '', p)


def constant(shader, p, value):
    node = expression(shader, u.MaterialExpressionConstant, -340, 120, r=value)
    assert L.connect_material_property(node, '', p)


def custom(shader, prop, names, code, vector=True):
    node = expression(shader, u.MaterialExpressionCustom, -280, 180)
    node.set_editor_property(
        'output_type', u.CustomMaterialOutputType.CMOT_FLOAT3
        if vector else u.CustomMaterialOutputType.CMOT_FLOAT1)
    node.set_editor_property('code', code)
    inputs = []
    for name, _ in names:
        pin = u.CustomInput()
        pin.set_editor_property('input_name', name)
        inputs.append(pin)
    node.set_editor_property('inputs', inputs)
    for i, (name, cls) in enumerate(names):
        source = expression(shader, cls, -630, 120 * i)
        assert L.connect_material_expressions(source, '', node, name)
    assert L.connect_material_property(node, '', prop)


def save(shader):
    L.recompile_material(shader)
    assert E.save_loaded_asset(shader, False)
    return shader


# A masked lit iris keeps the source opacity and eye highlights through blinking.
iris_tex = u.load_asset('/Game/AetherMecha/Characters/Lhaeira/Textures/T_LH_Iris')
iris_mask = import_file(D / 'Source/Woodland/MidnightIrisGlow.png', B + '/Textures',
                        'T_NW_CrimsonIris')
eye = create_shader('CrimsonIris', u.MaterialShadingModel.MSM_DEFAULT_LIT, u.BlendMode.BLEND_MASKED)
eye.set_editor_property('two_sided', True)
eye.set_editor_property('used_with_skeletal_mesh', True)
eye.set_editor_property('used_with_morph_targets', True)
surface = expression(eye, u.MaterialExpressionTextureSample, -680, 0, texture=iris_tex)
mask = expression(eye, u.MaterialExpressionTextureSample, -680, 300, texture=iris_mask)
gain = expression(eye,
                  u.MaterialExpressionScalarParameter,
                  -630,
                  540,
                  parameter_name='IrisIntensity',
                  default_value=17.)
radiance = expression(eye, u.MaterialExpressionMultiply, -300, 320)
assert L.connect_material_expressions(mask, 'RGB', radiance, 'A')
assert L.connect_material_expressions(gain, '', radiance, 'B')
assert L.connect_material_property(radiance, '', P.MP_EMISSIVE_COLOR)
assert L.connect_material_property(surface, 'RGB', P.MP_BASE_COLOR)
assert L.connect_material_property(surface, 'A', P.MP_OPACITY_MASK)
constant(eye, P.MP_ROUGHNESS, .38)
save(eye)
eye_instance = asset('MI_NW_LhaeiraIris', M, u.MaterialInstanceConstant,
                     u.MaterialInstanceConstantFactoryNew)
L.set_material_instance_parent(eye_instance, eye)
L.set_material_instance_scalar_parameter_value(eye_instance, 'IrisIntensity', 17.)
L.update_material_instance(eye_instance)
E.save_loaded_asset(eye_instance, False)

turbulence = import_file(D / 'Source/Woodland/VeilTurbulence.png', B + '/Textures',
                         'T_NW_VeilTurbulence')
turbulence.set_editor_property('srgb', False)
turbulence.set_editor_property('compression_settings', u.TextureCompressionSettings.TC_MASKS)
E.save_loaded_asset(turbulence, False)
veil = create_shader('AshVeil', blend=u.BlendMode.BLEND_TRANSLUCENT)
veil.set_editor_property('two_sided', True)
veil.set_editor_property('disable_depth_test', True)
veil.set_editor_property('translucency_pass', u.MaterialTranslucencyPass.MTP_BEFORE_DOF)
tint = expression(veil,
                  u.MaterialExpressionVectorParameter,
                  -360,
                  0,
                  parameter_name='MistColor',
                  default_value=u.LinearColor(2.65, .53, 4.95, 1))
assert L.connect_material_property(tint, '', P.MP_EMISSIVE_COLOR)
parameters = {'Extinction': .043, 'MaximumOpacity': .80, 'Frequency': 1.0, 'ForestBed': 0.}
optics = expression(veil, u.MaterialExpressionCustom, -360, 300)
optics.set_editor_property('output_type', u.CustomMaterialOutputType.CMOT_FLOAT1)
optics.set_editor_property('code', (Path(__file__).with_name('woodland_veil.ush')).read_text())
sources = [('Surface', u.MaterialExpressionWorldPosition),
           ('Camera', u.MaterialExpressionCameraPositionWS),
           ('Center', u.MaterialExpressionObjectPositionWS),
           ('Extent', u.MaterialExpressionObjectBounds),
           ('OpaqueDepth', u.MaterialExpressionSceneDepth),
           ('FragmentDepth', u.MaterialExpressionPixelDepth),
           ('Side', u.MaterialExpressionTwoSidedSign), ('T', u.MaterialExpressionTime),
           ('NoiseTex', u.MaterialExpressionTextureObjectParameter),
           ('Behind', u.MaterialExpressionSceneColor)]
sources.extend((name, u.MaterialExpressionScalarParameter) for name in parameters)
pins = []
for name, _ in sources:
    pin = u.CustomInput()
    pin.set_editor_property('input_name', name)
    pins.append(pin)
optics.set_editor_property('inputs', pins)
for index, (name, kind) in enumerate(sources):
    props = dict(
        parameter_name='DensityNoise',
        texture=turbulence,
        sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS) if name == 'NoiseTex' else {}
    if name in parameters:
        props = dict(parameter_name=name, default_value=parameters[name])
    node = expression(veil, kind, -760, index * 130, **props)
    assert L.connect_material_expressions(node, '', optics, name)
assert L.connect_material_property(optics, '', P.MP_OPACITY)
save(veil)
for suffix, color_value, density, opacity, frequency in [
    ('SingerMist', (2.65, .53, 4.95), .043, .80, 1.0),
    ('GroundMist', (1.9, .35, 3.75), .006, .46, .46),
    ('HighMist', (1.13, .31, 2.85), .0031, .34, .32),
    ('ForestBed', (1.48, .37, 2.49), .009, .32, .84)
]:
    instance = asset('MI_NW_' + suffix, M, u.MaterialInstanceConstant,
                     u.MaterialInstanceConstantFactoryNew)
    L.set_material_instance_parent(instance, veil)
    L.set_material_instance_scalar_parameter_value(instance, 'ForestBed', float(suffix == 'ForestBed'))
    L.set_material_instance_vector_parameter_value(instance, 'MistColor',
                                                   u.LinearColor(*color_value, 1))
    for param, value in zip(('Extinction', 'MaximumOpacity', 'Frequency'),
                            (density, opacity, frequency)):
        L.set_material_instance_scalar_parameter_value(instance, param, value)
    L.update_material_instance(instance)
    assert E.save_loaded_asset(instance, False)

palette = {}
for name, base, metal, rough in [('Sheath', (.046, .012, .061), .70, .37),
                                 ('Junction', (.165, .075, .19), .86, .27)]:
    shader = create_shader(name, u.MaterialShadingModel.MSM_DEFAULT_LIT)
    color(shader, P.MP_BASE_COLOR, base)
    constant(shader, P.MP_METALLIC, metal)
    constant(shader, P.MP_ROUGHNESS, rough)
    palette[name] = save(shader)

for name, rgb in [('Iris', (4.7, .12, 10.4)), ('Ultraviolet', (1.7, .075, 7.5)),
                  ('Node', (8.5, .55, 16.))]:
    shader = create_shader(name)
    # UV.y is arc length along each filament. Packets travel through bends and forks.
    code = ('float phase=frac(UV.y*.85-T*.23); float packet=exp(-65.*pow(phase-.5,2.)); '
            'return float3(%f,%f,%f)*(.40+1.25*packet);') % rgb
    custom(shader, P.MP_EMISSIVE_COLOR, [('UV', u.MaterialExpressionTextureCoordinate),
                                         ('T', u.MaterialExpressionTime)], code)
    palette[name] = save(shader)

# A signed-height stack of the luminous filaments gives the water their correct
# parallax as shots move. Rippled normals bend both their reflections and the sky.
field = import_file(D/'Source/Woodland/PondReflections.png', B+'/Textures', 'T_NW_PondReflectionField')
field.set_editor_property('srgb', False)
field.set_editor_property('compression_settings', u.TextureCompressionSettings.TC_MASKS)
E.save_loaded_asset(field, False)
water = create_shader('PondWater', u.MaterialShadingModel.MSM_DEFAULT_LIT)
water.set_editor_property('tangent_space_normal', False)
color(water, P.MP_BASE_COLOR, (.018,.038,.047))
constant(water, P.MP_ROUGHNESS, .155)
constant(water, P.MP_METALLIC, .15)
opt = expression(water, u.MaterialExpressionCustom, -280, 220,
                 output_type=u.CustomMaterialOutputType.CMOT_FLOAT3,
                 code=Path(__file__).with_name('pond_water.ush').read_text())
normal_out = u.CustomOutput()
normal_out.set_editor_property('output_name', 'RippleNormal')
normal_out.set_editor_property('output_type', u.CustomMaterialOutputType.CMOT_FLOAT3)
opt.set_editor_property('additional_outputs', [normal_out])
inputs = {'Pos': expression(water,u.MaterialExpressionWorldPosition,-800,0),
          'Eye': expression(water,u.MaterialExpressionCameraVectorWS,-800,110),
          'T': expression(water,u.MaterialExpressionTime,-800,220),
          'Field': expression(water,u.MaterialExpressionTextureObjectParameter,-800,360,
                              parameter_name='FilamentField', texture=field,
                              sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)}
pins = []
for name in inputs:
    pin = u.CustomInput()
    pin.set_editor_property('input_name', name)
    pins.append(pin)
opt.set_editor_property('inputs', pins)
for name, source in inputs.items():
    assert L.connect_material_expressions(source,'',opt,name)
assert L.connect_material_property(opt,'',P.MP_EMISSIVE_COLOR)
assert L.connect_material_property(opt,'RippleNormal',P.MP_NORMAL)
palette['PondWater'] = save(water)
palette['Litter'] = u.load_asset(M+'/MI_NW_DampLoam')
strand = create_shader('PondFilament')
custom(strand, P.MP_EMISSIVE_COLOR, [('UV',u.MaterialExpressionTextureCoordinate),('T',u.MaterialExpressionTime)],
       'float light=.78+.32*pow(.5+.5*cos(UV.y*9.-T*.88),4.); return light*float3(7.8,.43,17.2);')
palette['PondFilament'] = save(strand)
leaf = create_shader('WaterLeaf',u.MaterialShadingModel.MSM_DEFAULT_LIT)
leaf.set_editor_property('two_sided',True)
color(leaf,P.MP_BASE_COLOR,(.065,.032,.13))
constant(leaf,P.MP_METALLIC,.38)
constant(leaf,P.MP_ROUGHNESS,.28)
palette['WaterLeaf'] = save(leaf)

shader = create_shader('Ember')
color(shader, P.MP_EMISSIVE_COLOR, (65., 9., .27))
palette['Ember'] = save(shader)
shader = create_shader('Halo', blend=u.BlendMode.BLEND_ADDITIVE)
color(shader, P.MP_EMISSIVE_COLOR, (7.5, 1.07, .035))
custom(shader, P.MP_OPACITY, [('N', u.MaterialExpressionPixelNormalWS),
                              ('Eye', u.MaterialExpressionCameraVectorWS)],
       'float k=saturate(dot(normalize(N),normalize(Eye))); return .55*pow(k,11.);', False)
palette['Halo'] = save(shader)

shader = create_shader('BootContact', blend=u.BlendMode.BLEND_TRANSLUCENT)
color(shader, P.MP_EMISSIVE_COLOR, (.0004, .00017, .0007))
custom(shader, P.MP_OPACITY, [('UV', u.MaterialExpressionTextureCoordinate)],
       'float2 p=UV*2.-1.; float r=dot(p,p); return .57*pow(saturate(1.-r),2.9);', False)
save(shader)

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
u.SystemLibrary.execute_console_command(world, 'Interchange.FeatureFlags.Import.FBX 0')
options = u.FbxImportUI()
for k, v in dict(automated_import_should_detect_type=False,
                 mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH,
                 import_mesh=True,
                 import_as_skeletal=False,
                 import_materials=False,
                 import_textures=False).items():
    options.set_editor_property(k, v)
for k, v in dict(combine_meshes=True,
                 auto_generate_collision=False,
                 generate_lightmap_u_vs=False,
                 normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS).items():
    options.static_mesh_import_data.set_editor_property(k, v)
for path in sorted((D / 'Source/Meshes').glob('SM_NW_*.fbx')):
    mesh = import_file(path, B + '/Meshes', path.stem, options)
    for i, slot in enumerate(mesh.static_materials):
        key = str(slot.material_slot_name).split('.')[0]
        mesh.set_material(i, palette[key])
    assert E.save_loaded_asset(mesh, False)
mouth_shading.material()
print('MIDNIGHT_ASSETS_READY')
