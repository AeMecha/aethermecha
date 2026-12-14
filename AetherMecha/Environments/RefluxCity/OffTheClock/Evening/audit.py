"""Bone-tip and prop-space checks in cm before compression. This checks registration,
not the volume of the deformed skin. See Contact/ for picture checks at each action."""

from measure import rehearsal, mark, p, np
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import json


def plants(part):
    result = {}
    for side in "LR":
        pos = mark(side + "_Foot")
        anchors, _, swing = p.foot_plant(side)
        use = (p.stand > 0.99) & (swing < 0.0001)
        if part == "Supper":
            use &= (p.t > 5.9) & (np.arange(len(p.t)) != 239)
        keep = use[:-1] & use[1:]
        drift = np.linalg.norm(np.diff(pos, axis=0)[keep], axis=1)
        assert len(drift) > 10 and drift.max() < 0.001
        result[side] = dict(
            loaded_pairs=len(drift), max_drift_cm_per_frame=round(float(drift.max()), 6)
        )
    return result


def registration():
    result = {}
    rehearsal("Workshop")
    at = 529
    switch = mark("R_Index3_end")[at] - p.obj["TestButton"][at, :3]
    assert np.allclose(switch, [0, 0, 2.77], atol=0.01)
    result["switch_at_529"] = switch.round(3).tolist()
    axis = p.obj["IndexRing"][220:247, :2]
    for digit in ["Index", "Thumb"]:
        distance = np.linalg.norm(
            mark("L_" + digit + "3_end")[220:247, :2] - axis, axis=1
        )
        result["dial_" + digit + "_radii_cm"] = [
            round(float(v), 3) for v in (distance.min(), distance.max())
        ]
    p.bake(True)
    result["keys"] = {}
    for ch, b in zip("GHLI", ["L_Middle", "L_Index", "R_Index", "R_Middle"]):
        frames = np.where(p.strokes[ch] > 0.95)[0]
        d = (mark(b + "3_end") - p.obj["Key" + ch][:, :3])[frames]
        assert np.allclose(d[:, 2], 1.18, atol=0.01) and np.abs(d[:, :2]).max() < 0.9
        result["keys"][ch] = dict(
            presses=int(1 + (np.diff(frames) > 1).sum()),
            max_xy_cm=np.abs(d[:, :2]).max(axis=0).round(3).tolist(),
            pad_height_cm=round(float(np.mean(d[:, 2])), 3),
        )
    rehearsal("Delivery")
    result["outbound"] = plants("Delivery")
    door = mark("R_Index3_end")[311] - p.obj["Release"][311, :3]
    assert np.allclose(door, [0, -2.27, 0], atol=0.01)
    result["release_at_311"] = door.round(3).tolist()
    fan = p.obj["Fan 0"][-1].copy()
    rehearsal("Supper")
    result["return"] = plants("Supper")
    delta = fan - p.obj["Fan 0"][0]
    delta[3:] = (delta[3:] + 180) % 360 - 180
    assert np.allclose(delta, 0, atol=0.01)
    result["fan_seam_cm_degrees"] = delta.round(3).tolist()
    assert p.vis["Slice"][-1] == (619, False) and p.vis["Bitten"][-1] == (619, True)
    assert np.array_equal(p.obj["Slice"], p.obj["Bitten"])
    assert np.allclose(p.box[272:], [-186, -95, 41.25], atol=0.01)
    result["carton_settled"] = 272
    result["bitten"] = 619
    return result


if __name__ == "__main__":
    with redirect_stdout(StringIO()):
        data = registration()
    print(data)
    Path("ContactChecks.json").write_text(json.dumps(data, indent=2) + "\n")
