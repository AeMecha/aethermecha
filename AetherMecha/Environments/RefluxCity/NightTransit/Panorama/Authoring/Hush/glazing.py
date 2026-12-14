import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from berth import *

seq, actors = c.clone(PRE, "Coach", "Coach", "Coach")
m = load(G + "/M_Laminate")
P = b.PROP
r = M.get_material_property_input_node(m, P.MP_ROUGHNESS)
r.set_editor_property(
    "code",
    r.get_editor_property("code").split("return")[0]
    + "return .023+.044*R.r+.206*mist;",
)
m.set_editor_property("two_sided", True)
col = M.get_material_property_input_node(m, P.MP_BASE_COLOR)
col.set_editor_property("constant", b.COLOR(0.41, 0.52, 0.55, 1))
nd = M.get_material_property_input_node(m, P.MP_METALLIC) or b.expr(
    m, u.MaterialExpressionConstant, -420, -580, r=0.89
)
assert M.connect_material_property(nd, "", P.MP_METALLIC)
nd.set_editor_property("r", 0.94)
o = M.get_material_property_input_node(m, P.MP_OPACITY)
o.set_editor_property(
    "code",
    o.get_editor_property("code").split("return")[0] + "return .205+.67*F+.17*mist;",
)
M.recompile_material(m)
b.save(m)
for n in [
    "Jay / window edge",
    "Ryder / window book light",
    "Jay / passing sign",
    "Neoma / passing sign",
]:
    actors[n].light_component.set_editor_property("specular_scale", 0.0)
pp = actors["Night stock"].get_editor_property("settings")
for k in [
    "override_lumen_front_layer_translucency_reflections",
    "lumen_front_layer_translucency_reflections",
]:
    pp.set_editor_property(k, True)
actors["Night stock"].set_editor_property("settings", pp)
study(load(G + "/LS_Pane"), actors, "Pane", (107, 119, 225), (-41, 134, 215), 27, 5)
c.save(seq)
