"""Read-only route inspection for guest actors, rig and cuts."""

import sys
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent / "Warmth"))
from common import u, b, G, RAW

out = RAW.parent / "Nightglass"
for folder, part in [(b.P + "/Hush", "Return"), (G, "Works"), (G, "Depths")]:
    assert b.LEVEL.load_level(folder + "/L_" + part)
    seq = u.load_asset(folder + "/LS_" + part)
    with open(out / (part + ".txt"), "w") as file:
        for n, a in {
            a.get_actor_label(): a for a in b.ACTORS.get_all_level_actors()
        }.items():
            if isinstance(a, u.Light):
                lc = a.light_component
                print(
                    n,
                    lc.intensity,
                    lc.get_light_color(),
                    lc.cast_shadows,
                    getattr(lc, "intensity_units", None),
                    file=file,
                )
            if isinstance(a, u.StaticMeshActor) and any(
                s in n
                for s in (
                    "Azure Gate",
                    "Night local",
                    "Passenger car",
                    "Companion seat",
                    "Hush /",
                    "Rail /",
                )
            ):
                print("Mesh", n, a.static_mesh_component.static_mesh, file=file)
        for k in seq.get_bindings():
            print(
                k.get_display_name(),
                [
                    (
                        str(t.get_display_name()),
                        [
                            (s.get_start_frame(), s.get_end_frame())
                            for s in t.get_sections()
                        ],
                    )
                    for t in k.get_tracks()
                ],
                file=file,
            )
print("WARMTH_READY")
