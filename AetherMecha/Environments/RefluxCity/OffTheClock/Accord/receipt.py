"""Attach the inverted insert in both copies without touching any animation or sound tracks."""

import sys, math
from pathlib import Path

home = Path(__file__).resolve().parent
parent = home.parent / "Meridian"
sys.path[:0] = [str(parent), str(home.parent / "Contacts")]
import salvage
from workshop import *
import workshop

G = c.G = workshop.G = G0 + "/Accord"
old = load(G0 + "/Meridian/SM_RM_Receipt")
palette = {
    str(s.material_slot_name): s.material_interface for s in old.static_materials
}
# Reuse original import recipe without touching the Meridian stamps.
text = (parent / "salvage.py").read_text()
text = (
    text[text.index("def rigging(") : text.index("flag.touch()") + len("flag.touch()")]
    .replace('Path(__file__).with_name("Source")', "home")
    .replace("MovieRenders/Meridian", "MovieRenders/Accord")
)
exec(text)
rigging(b, u, G, palette, ["Receipt"])
new = load(G + "/SM_RM_Receipt")
assert new.get_num_triangles(0) == old.get_num_triangles(0)
assert [s.material_interface for s in old.static_materials] == [
    s.material_interface for s in new.static_materials
]
for part in ["Delivery", "Supper"]:
    seq, actors = c.clone(G0 + "/Aside", part, part, part)
    sm = actors["Receipt"].static_mesh_component
    assert sm.static_mesh in (old, new)
    sm.set_static_mesh(new)
    c.save(seq)
    print("HOME_READY", part, new.get_num_triangles(0), new.get_bounding_box())
