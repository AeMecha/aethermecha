"""Matched windows, measured in local rest space. Surface contact requires picture review."""

from review import out, raw, parts, np, json
from scipy.spatial.transform import Rotation as R
from perform import city

rigs = {
    "Jay": json.loads((city / "DreamsTunnel/Source/joints.json").read_text())["ref"],
    "Ryder": json.loads(
        (city / "NightTransit/Source/Ryder_Transit_bind.json").read_text()
    ),
}
import gzip

windows = {
    "socket": ("Workshop", "Ryder", 272, 454),
    "scroll": ("Workshop", "Jay", 580, 663),
    "type": ("Workshop", "Jay", 123, 167),
    "dial": ("Workshop", "Ryder", 219, 252),
    "switch": ("Workshop", "Ryder", 505, 560),
    "rise": ("Delivery", "Ryder", 143, 188),
    "cross": ("Delivery", "Ryder", 190, 292),
    "carry": ("Supper", "Ryder", 146, 239),
    "seat": ("Supper", "Ryder", 240, 275),
    "bite": ("Supper", "Ryder", 600, 640),
    "offer": ("Supper", "Ryder", 733, 821),
}
result = {}
for key, path in [("6cd4ab19", raw.parent / "Foundry"), ("Meridian", raw)]:
    all_parts = {
        n: json.load(gzip.open(path / (n + ".json.gz")))["characters"] for n in parts
    }
    data = result[key] = {}
    for label, (part, who, a, b) in windows.items():
        joints = all_parts[part][who]["bones"]
        report = data[label] = {}
        for name, track in joints.items():
            if not name.startswith("J_Bip_"):
                continue
            q = R.from_quat(np.array(track)[a:b, 3:])
            flex = np.rad2deg(
                (q * R.from_quat(rigs[who][name][1][3:7]).inv()).magnitude()
            )
            turn = np.rad2deg((q[1:] * q[:-1].inv()).magnitude())
            assert np.isfinite(turn).all()
            report[name[6:]] = dict(
                min_deg=round(float(flex.min()), 2),
                max_deg=round(float(flex.max()), 2),
                max_step_deg=round(float(turn.max()), 2),
            )
        print(
            label,
            key,
            max(
                (r["max_deg"], k)
                for k, r in report.items()
                if k.endswith(("1", "2", "3"))
            ),
            max(
                (r["max_step_deg"], k)
                for k, r in report.items()
                if k.endswith(("1", "2", "3"))
            ),
        )
(out / "MotionRanges.json").write_text(json.dumps(result, indent=1) + "\n")
