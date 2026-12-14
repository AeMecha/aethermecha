import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from stagekit import *

assert b.LEVEL.load_level(BASE + "/L_Coach")
actors = {a.get_actor_label(): a for a in b.ACTORS.get_all_level_actors()}
data = {}
for n, label in SEATS.items():
    a = actors[label]
    sk = a.skeletal_mesh_component
    m = sk.skeletal_mesh_asset
    t = data[n] = {
        "mesh": m.get_path_name(),
        "skeleton": m.skeleton.get_path_name(),
        "morphs": list(map(str, m.get_all_morph_target_names())),
        "m": {},
        "transform": str(a.get_actor_transform()),
    }
    for i, sl in enumerate(m.materials):
        mat = sk.get_material(i)
        v = t["m"][str(sl.material_slot_name)] = {
            "path": mat.get_path_name(),
            "orig": sl.material_interface.get_path_name(),
        }
        if isinstance(mat, u.MaterialInstanceConstant):
            v["parent"] = mat.get_editor_property("parent").get_path_name()
            for f in ["texture", "scalar", "vector"]:
                for k in getattr(M, "get_" + f + "_parameter_names")(mat):
                    val = getattr(M, "get_material_instance_" + f + "_parameter_value")(
                        mat, k
                    )
                    v[str(k)] = val.get_name() if f == "texture" and val else str(val)
for a in actors.values():
    if isinstance(a, u.GroomActor):
        sk = a.get_component_by_class(u.GroomComponent)
        print("GROOM", a.get_actor_label(), sk.get_material(0))
(HERE / "Unreal_sources.json").write_text(
    re.sub(r" \(0x[0-9a-fA-F]+\)", "", json.dumps(data, indent=1))
)
print("WARMTH_READY sources")
