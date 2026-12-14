import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from stagekit import *

seq, actors = c.clone(PRE, "Coach", "Coach", "Coach")
with (RAW / "report").open("w") as out:
    for n, a in actors.items():
        if not isinstance(a, (u.Light, u.StaticMeshActor, u.CineCameraActor)):
            continue
        if isinstance(a, u.Light):
            lc = a.light_component
            print(
                "light",
                n,
                a.get_actor_location(),
                a.get_actor_rotation(),
                lc.intensity,
                [
                    getattr(lc, t, None)
                    for t in [
                        "source_height",
                        "source_width",
                        "attenuation_radius",
                        "source_radius",
                    ]
                ],
                file=out,
            )
        elif isinstance(a, u.StaticMeshActor):
            m = a.static_mesh_component.static_mesh
            if m:
                print(
                    n,
                    m.get_name(),
                    a.get_actor_location(),
                    a.get_actor_scale3d(),
                    file=out,
                )
        else:
            print(
                "CAM",
                n,
                a.get_actor_location(),
                a.camera_component.current_focal_length,
                file=out,
            )
    for k in seq.get_bindings():
        print(
            "bound",
            k.get_display_name(),
            ",".join(str(t.get_display_name()) for t in k.get_tracks()),
            file=out,
        )
    for f in range(715, 923, 10):
        print(f, c.rail(f), file=out)
c.save(seq)
