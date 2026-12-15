import bpy, numpy as np
from pathlib import Path

home = Path(__file__).resolve().parent
out = Path("/mnt/MECHA/UnrealProjects/AetherMecha/Saved/MovieRenders/Purchase")
for name in ["ServiceRail", "Socket", "Adjuster", "Ratchet"]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(
        filepath=str(home.parent / "Meridian/Source" / f"SM_RM_{name}.fbx")
    )
    (o,) = bpy.context.scene.objects
    o.data.calc_loop_triangles()
    v = np.array([o.matrix_world @ a.co for a in o.data.vertices]) * [100, 100, 100]
    t = np.array([list(f.vertices) for f in o.data.loop_triangles])
    print(name, v.min(0), v.max(0))
    np.savez_compressed(out / f"{name}.npz", v=v, t=t)
