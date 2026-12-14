"""Carry the same vehicle, cast and spill through the exterior negative."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from line import c, u, ORIGIN, dress, lights, load, CAST, job

for part in ("Works", "Depths"):
    seq, actors = c.clone(ORIGIN, part, part, part)
    dress(seq, actors, True)
    lights(seq, actors, True)
    for label, clip in [
        ("Harlan / off shift", "A_Harlan_Rest"),
        ("Neoma / by the vestibule rail", "A_Neoma_KiKi"),
    ]:
        a = load(CAST + "/" + clip)
        assert a
        sk = actors[label].skeletal_mesh_component
        s = (
            c.binding(seq, label)
            .find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack)[0]
            .get_sections()[0]
        )
        sk.set_animation(a)
        p = s.params
        p.animation = a
        s.params = p
    if part == "Works":
        job(part, "Crossing", 0, 330)
        job(part, "Reverse", 186, 187, opening=True)
        job(part, "Runout", 0, 330, 1280, 3, 12, True)
    else:
        job(part, "City", 330, 504)
        job(part, "CityDepth", 330, 504, 1920, 1)
    c.save(seq)
