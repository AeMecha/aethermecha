"""World-space checks against the animation read back from disk by the Unreal editor."""

from pathlib import Path
import numpy as np, json
from scipy.spatial.transform import Rotation as R

home = Path(__file__).resolve().parent
saved = json.loads((home / "EnginePoses.json").read_text())


def pose(label, bone):
    origin, q, frames = saved[label]
    v, r, ref = map(np.array, zip(*(fr[bone] for fr in frames.values())))
    return origin + R.from_quat(q).apply(v), (
        R.from_quat(q) * R.from_quat(r) * R.from_quat(ref).inv()
    ).apply([0, 1, 0])


def both(label):
    return [
        np.mean(pair, axis=0)
        for pair in zip(*(pose(label, "J_Adj_" + k + "_FaceEye") for k in "LR"))
    ]


def unit(a):
    return a / np.linalg.norm(a, axis=1)[:, None]


report = {}
for label in ["Ryder", "Ryder Accord"]:
    eyes, forward = both(label)
    aim = both("Jay")[0] - eyes
    errors = np.rad2deg(np.arccos((unit(forward) * unit(aim)).sum(1).clip(-1, 1)))
    j = 528 - 504
    report[label] = dict(
        Jay_cm=both("Jay")[0][j].round(2).tolist(),
        Ryder_cm=eyes[j].round(2).tolist(),
        distance_cm=float(np.linalg.norm(aim[j])),
        angle_error_at_528=float(errors[j]),
        error_deg=errors.round(2).tolist(),
    )
for side in "LR":
    b = "J_Bip_" + side + "_Hand"
    report[side + "_wrist_max_delta_cm"] = float(
        np.max(np.linalg.norm(pose("Ryder", b)[0] - pose("Ryder Accord", b)[0], axis=1))
    )
print(
    {
        k: {k2: v2 for k2, v2 in v.items() if k2 != "error_deg"}
        if isinstance(v, dict)
        else v
        for k, v in report.items()
    }
)
(home / "EngineCheck.json").write_text(json.dumps(report, indent=1) + "\n")
