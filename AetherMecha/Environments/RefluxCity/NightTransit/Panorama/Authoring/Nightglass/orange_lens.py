"""Blue irises behind a light orange industrial lens. Preserve the frame and reflection tracks."""

from pathlib import Path
import sys, gc

sys.path.insert(0, str(Path(__file__).resolve().parent))
from line import u, b, G, CAST, job


def apply():
    lens = b.dup(CAST + "/MI_KiKi_Ryder_Lens", G + "/MI_Ryder_Amber")
    base = CAST.rsplit("/", 2)[0] + "/M_Ryder_BulletinGlass"
    glass = b.dup(base, G + "/M_AmberReturn")

    def reflection(m):
        e = b.M.get_material_property_input_node(m, b.PROP.MP_EMISSIVE_COLOR)
        return next(
            n
            for n in b.M.get_inputs_for_material_expression(m, e)
            if isinstance(n, u.MaterialExpressionCustom)
        )

    code = reflection(u.load_asset(base)).get_editor_property("code")
    # Narrow, dim, amber window return on the optical coating, with a clear centre.
    i = code.rindex("return ")
    reflection(glass).set_editor_property(
        "code",
        code[:i]
        + """
float rim=smoothstep(.25,1.9,abs(h-.32));
float up=smoothstep(-1.45,1.65,h);
float3 amber=float3(.94,.183,.0099)*(.56+.46*rim+.26*up);
return amber+"""
        + code[i + 7 :],
    )
    b.M.recompile_material(glass)
    b.save(glass)
    b.M.set_material_instance_parent(lens, glass)
    b.M.set_material_instance_vector_parameter_value(
        lens, "Tint", u.LinearColor(2.3, 0.58, 0.09, 1)
    )
    for k, v in [("OpticalDensity", 0.369), ("Roughness", 0.137), ("Specular", 0.164)]:
        b.M.set_material_instance_scalar_parameter_value(lens, k, v)
    b.M.update_material_instance(lens)
    b.save(lens)
    for part in ("Coach", "Works", "Depths"):
        assert b.LEVEL.load_level(G + "/L_" + part)
        a = next(
            a
            for a in b.ACTORS.get_all_level_actors()
            if a.get_actor_label() == "Ryder / aisle seat"
        )
        sk = a.skeletal_mesh_component
        i = sk.get_material_index("Ryder_Lens")
        assert i >= 0
        sk.modify()
        sk.set_material(i, lens)
        assert sk.get_material(i) == lens
        assert b.LEVEL.save_current_level()
    job("Coach", "LensCheck", 951, 952, 1920, 5, 1, True)


apply()
gc.collect()
u.SystemLibrary.collect_garbage()
print("WARMTH_READY amber")
