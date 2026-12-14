import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from stagekit import *
from studio import models, actors


def main():
    models(False)
    for a in actors.get_all_level_actors():
        if isinstance(a, u.RectLight):
            v = a.get_actor_location()
            cpt = a.light_component
            cpt.set_intensity(17 if v.y % 800 > 400 else (8 if v.x > 0 else 13))
    for i in range(2):
        p = V(113, i * 800 + 10, 126)
        r = u.MathLibrary.find_look_at_rotation(p, V(3, i * 800, 156))
        a = next(
            (
                a
                for a in actors.get_all_level_actors()
                if a.get_actor_label() == "Bounce" + str(i)
            ),
            None,
        ) or actors.spawn_actor_from_class(u.RectLight, p, r)
        a.set_actor_label("Bounce" + str(i))
        cp = a.light_component
        cp.set_mobility(u.ComponentMobility.MOVABLE)
        cp.set_intensity(5.8)
        cp.set_source_width(105)
        cp.set_source_height(85)
        cp.set_attenuation_radius(240)
    c.save(load(G + "/LS_Study"))
    setup("Study", "Meter", 0, 6, 640, 1)
    setup("Study", "OriginalPath", 0, 6, 1280, 12)


main()
