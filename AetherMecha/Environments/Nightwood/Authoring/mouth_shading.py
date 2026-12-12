"""Soften the perioral lighting on the Nightwood performance while retaining its lip animation."""
from pathlib import Path
import json, math
import unreal as u

B = '/Game/AetherMecha/Environments/Nightwood'
C = '/Game/AetherMecha/Characters/Lhaeira/Materials'
M = B + '/Materials'
D = Path(__file__).resolve().parents[1]
E, L = u.EditorAssetLibrary, u.MaterialEditingLibrary
axes = ['MouthHead' + k for k in 'XYZW']


def material():
    parent = E.load_asset(C + '/MI_LH_Face')
    face = E.load_asset(M + '/MI_NW_LhaeiraFace')
    path = M + '/M_NW_SoftFace'
    master = E.load_asset(path) if E.does_asset_exist(path) else E.duplicate_asset(
        C + '/M_LH_Skin', path)
    assert master
    task = u.AssetImportTask()
    task.filename = str(D / 'Source/Woodland/PerioralShading.png')
    task.destination_path = B + '/Textures'
    task.destination_name = 'T_NW_PerioralShading'
    task.automated = True
    task.replace_existing = True
    task.save = True
    u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    tex = E.load_asset(task.destination_path + '/' + task.destination_name)
    tex.set_editor_property('srgb', False)
    tex.set_editor_property('compression_settings', u.TextureCompressionSettings.TC_MASKS)
    E.save_loaded_asset(tex, False)
    if axes[0] not in list(map(str, L.get_scalar_parameter_names(master))):

        def expr(cls, x, y, **props):
            e = L.create_material_expression(master, cls, x, y)
            for k, v in props.items():
                e.set_editor_property(k, v)
            return e

        normal = expr(u.MaterialExpressionTextureSample,
                      -1280,
                      1180,
                      texture=tex,
                      sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)
        quat = expr(
            u.MaterialExpressionCustom,
            -670,
            1310,
            output_type=u.CustomMaterialOutputType.CMOT_FLOAT3,
            code=
            'float3 n=N*2.-1.; float4 q=normalize(float4(X,Y,Z,W)); return normalize(n + 2.*cross(q.xyz,cross(q.xyz,n)+q.w*n));'
        )
        nodes = [('N', normal, 'RGB')]
        for i, name in enumerate(axes):
            param = expr(u.MaterialExpressionScalarParameter,
                         -1240,
                         1470 + i * 130,
                         parameter_name=name,
                         default_value=float(i == 3))
            nodes.append((name[-1], param, ''))
        pins = []
        for name, _, _ in nodes:
            pin = u.CustomInput()
            pin.set_editor_property('input_name', name)
            pins.append(pin)
        quat.set_editor_property('inputs', pins)
        for name, src, out in nodes:
            assert L.connect_material_expressions(src, out, quat, name)
        tangent = expr(
            u.MaterialExpressionTransform,
            -455,
            1230,
            transform_source_type=u.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_LOCAL,
            transform_type=u.MaterialVectorCoordTransform.TRANSFORM_TANGENT)
        assert L.connect_material_expressions(quat, '', tangent, '')
        flat = expr(u.MaterialExpressionConstant3Vector,
                    -480,
                    1090,
                    constant=u.LinearColor(0, 0, 1, 1))
        blend = expr(u.MaterialExpressionLinearInterpolate, -180, 1120)
        for a, out, inlet in [(flat, '', 'A'), (tangent, '', 'B'), (normal, 'A', 'Alpha')]:
            assert L.connect_material_expressions(a, out, blend, inlet)
        assert L.connect_material_property(blend, '', u.MaterialProperty.MP_NORMAL)
        L.recompile_material(master)
        assert E.save_loaded_asset(master, False)
    # The performance instance already owns its forest vein mask. Its albedo,
    # skin colour and specular values previously came from the character parent.
    L.set_material_instance_parent(face, master)
    L.set_material_instance_texture_parameter_value(
        face, 'Surface', L.get_material_instance_texture_parameter_value(parent, 'Surface'))
    L.set_material_instance_vector_parameter_value(
        face, 'Tint', L.get_material_instance_vector_parameter_value(parent, 'Tint'))
    for key in ['Roughness', 'Metallic', 'Specular']:
        L.set_material_instance_scalar_parameter_value(
            face, key, L.get_material_instance_scalar_parameter_value(parent, key))
    L.update_material_instance(face)
    assert E.save_loaded_asset(face, False)


def bake_head_frame():
    # Follow the actual skinned head, including retargeting and the dance. These
    # material curves carry orientation only. All lip and bone tracks stay intact.
    anim = E.load_asset(B + '/Performance/A_Lhaeira_DoorBeneathTheNight')
    skel = E.load_asset('/Game/AetherMecha/Characters/Lhaeira/SK_Lhaeira_Skeleton')
    ref = json.loads((D / 'Source/cast_motion.json').read_text())['target']['J_Bip_C_Head'][-1][3:]
    inv = u.Quat(-ref[0], -ref[1], -ref[2], ref[3])
    opts = u.AnimPoseEvaluationOptions()
    data = []
    duration = anim.get_play_length()
    for f in range(math.ceil(duration * 30) + 1):
        t = min(f / 30., duration)
        pose = u.AnimPoseExtensions.get_anim_pose_at_time(anim, t, opts)
        bone = u.AnimPoseExtensions.get_bone_pose(pose, 'J_Bip_C_Head', u.AnimPoseSpaces.WORLD)
        q = bone.rotation * inv
        sign = 1 if q.w >= 0 else -1
        data.append((t, [sign * k for k in (q.x, q.y, q.z, q.w)]))
    controller = anim.controller
    controller.open_bracket('Follow the head for the perioral shading', False)
    for i, name in enumerate(axes):
        ident = u.AnimationCurveIdentifier()
        ident.set_curve_identifier(name, u.RawCurveTrackTypes.RCT_FLOAT)
        if not u.AnimationLibrary.does_curve_exist(anim, name, u.RawCurveTrackTypes.RCT_FLOAT):
            assert controller.add_curve(ident, 4, False)
        skel.add_curve_meta_data(name)
        skel.set_curve_meta_data_material(name, True)
        keys = [
            u.RichCurveKey(time=t, value=q[i], interp_mode=u.RichCurveInterpMode.RCIM_LINEAR)
            for t, q in data
        ]
        assert controller.set_curve_keys(ident, keys, False)
    controller.close_bracket(False)
    assert E.save_loaded_asset(anim, False)
    assert E.save_loaded_asset(skel, False)
    print('HEAD_CURVE_RANGES',
          [(min(q[i] for _, q in data), max(q[i] for _, q in data)) for i in range(4)])


if __name__ == '__main__':
    material()
    bake_head_frame()
    print('PERIORAL_SHADING_READY')
