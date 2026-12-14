"""Ryder's irises only. Preserve KiKi's UVs, lid shadows, pupils and lens coating."""

from pathlib import Path
import sys, gc

sys.path.insert(0, str(Path(__file__).resolve().parent))
from line import u, b, G, CAST, load, job


def apply():
    m = b.dup(CAST + "/M_Portrait_Iris", G + "/M_Ryder_Iris")
    node = b.M.get_material_property_input_node(m, b.PROP.MP_BASE_COLOR)
    # The original ink is amber. Preserve its radial value and the existing ink outline.
    original = b.M.get_material_property_input_node(
        load(CAST + "/M_Portrait_Iris"), b.PROP.MP_BASE_COLOR
    ).get_editor_property("code")
    assert "Ink*Tint" in original
    node.set_editor_property(
        "code",
        original.replace("Ink*Tint", "dot(Ink,float3(.49,.42,.09))*Tint").replace(
            "float3(.028,.026,.021)", "float3(.014,.035,.061)"
        ),
    )
    b.M.recompile_material(m)
    b.save(m)
    v = b.dup(CAST + "/MI_KiKi_Ryder_Iris", G + "/MI_Ryder_Blue")
    b.M.set_material_instance_parent(v, m)
    b.M.set_material_instance_vector_parameter_value(
        v, "Tint", u.LinearColor(0.34, 0.99, 1.93, 1.0)
    )
    b.M.update_material_instance(v)
    b.save(v)
    for name in ("Coach", "Works", "Depths"):
        assert b.LEVEL.load_level(G + "/L_" + name)
        a = next(
            a
            for a in b.ACTORS.get_all_level_actors()
            if a.get_actor_label() == "Ryder / aisle seat"
        )
        sk = a.skeletal_mesh_component
        idx = sk.get_material_index("Ryder_Iris")
        assert idx >= 0, sk.get_material_slot_names()
        sk.modify()
        sk.set_material(idx, v)
        assert sk.get_material(idx) == v
        assert b.LEVEL.save_current_level()
    job("Coach", "BlueCheck", 951, 952, 1920, 5, 1, True)


apply()
gc.collect()
u.SystemLibrary.collect_garbage()
print("WARMTH_READY blue iris")
