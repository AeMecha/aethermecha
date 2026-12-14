"""Inspect actual wrist bend separately from twist in the local rotation tracks."""

from measure import rehearsal, mark, np
from contextlib import redirect_stdout
from pathlib import Path
import json, io

windows = {
    "Workshop": {"lift": (272, 309), "seated": (313, 424), "test": (520, 541)},
    "Delivery": {"walk": (195, 291), "release": (307, 316)},
    "Supper": {
        "turn": (125, 145),
        "carry": (162, 219),
        "bite": (604, 627),
        "withdraw": (628, 665),
        "rest": (730, 805),
    },
}
results = {}
for part, ranges in windows.items():
    with redirect_stdout(io.StringIO()):
        rehearsal(part)
    results[part] = {}
    for side in ("R_", "L_"):
        # Centre of the palm to the middle knuckle estimates the hand axis.
        wrist = mark(side + "Hand")
        arm = wrist - mark(side + "LowerArm")
        hand = mark(side + "Middle1") - wrist
        dot = (arm * hand).sum(1)
        angle = np.degrees(np.arctan2(np.linalg.norm(np.cross(arm, hand), axis=1), dot))
        for label, (a, b) in ranges.items():
            sample = angle[a : b + 1]
            assert np.isfinite(sample).all()
            result = results[part].setdefault(label, {"range": [a, b]})
            result[side[0]] = {
                "min_median_max_deg": np.percentile(sample, [0, 50, 100])
                .round(2)
                .tolist(),
                "max_frame": int(sample.argmax() + a),
            }
Path(__file__).with_name("WristChecks.json").write_text(
    json.dumps(results, indent=2) + "\n"
)
