import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from stagekit import *
from studio import models, actors


def main():
    from shaders import finish

    hair = finish()
    models(True)
    setup("Study", "Check", 0, 6, 768, 2)
    setup("Study", "RefinedPath", 0, 6, 1280, 12)
    seq, seats = c.clone(BASE, "Coach", "Coach", "Coach")
    for n, label in SEATS.items():
        sk = seats[label].skeletal_mesh_component
        sk.set_skeletal_mesh_asset(load(G + "/SK_" + n + "_Cast"))
        sk.set_editor_property("override_materials", [])
        sk.set_forced_lod(1)
    seats["Jay / hair under beanie"].get_component_by_class(
        u.GroomComponent
    ).set_material(0, hair)
    setup("Coach", "CheckSeat", 826, 828, 1600, 4)
    setup("Coach", "PairPath", 826, 827, 2560, 40)
    setup("Coach", "Lines", 716, 922, 1600, 5)
    c.save(seq)


main()
