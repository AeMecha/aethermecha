"""Verify the motion on the authored rigs and the exported prop clock, in cm."""

from measure import *
from scipy.io import wavfile
import json
from audio import sound
from blocking import clips
from pathlib import Path

rehearsal("Workshop")
r = p.obj["Ratchet"]


def off(name):
    return p.rot("z", r[:, 5]).inv().apply(mark("R_" + name) - r[:, :3]) - [
        -14.9,
        0,
        4.3,
    ]


audit = {}
a, b = 279, 454
w = p.rot("x",p.work.swivel(p.t,p.wave)).inv().apply(off("Hand"))[a:b]
audit["grip_error_cm"] = float(np.linalg.norm(w - [-1.08, -5.95, 3.99], axis=1).max())
assert audit["grip_error_cm"] < 0.017
for d in ("Index", "Middle", "Ring", "Little", "Thumb"):
    audit[d] = [off(d + i)[325].round(3).tolist() for i in ("1", "2", "3", "3_end")]
nut = p.obj["Adjuster"]
soc = p.obj["Socket"]
audit["max_axis_offset_cm"] = float(abs(nut[313:425, :2] - soc[313:425, :2]).max())
assert audit["max_axis_offset_cm"] < 0.0001 and np.allclose(nut[:, 5], soc[:, 5])
assert np.allclose(soc[313:425, 2], 95.43)
for name, t0, t1 in [("Teeth", 346, 377), ("Pawl", 411, 418)]:
    frame = next(v for k, v, gain in clips["Workshop"] if k == name)
    sr, data = wavfile.read(sound / (name + ".wav"))
    loud = (
        np.where(np.max(np.abs(data), axis=1) > np.abs(data).max() * 0.135)[0] / 2000
        + frame
    )
    assert abs(loud[0] - t0) < 1 and abs(loud[-1] - t1) < 2
    assert np.ptp(nut[t0 : t1 + 1, 5]) == 0 and np.all(np.diff(r[t0 : t1 + 1, 5]) > 0)
    audit[name] = dict(
        freewheel=[t0, t1], clicks=[round(float(x), 2) for x in loud[[0, -1]]]
    )
p.bake(True)
for ch, i in zip("GHIL", [187, 192, 196, 200]):
    assert p.strokes[ch][i] > 0.95
    audit["key" + ch] = i
dt = mark("R_Index3_end")[595:647] - [49.9, -95.4, 77.9]
dist = np.linalg.norm(dt, axis=1)
audit["trackball_cm"] = [round(float(x), 3) for x in [dist.min(), dist.max()]]
print(audit)
Path("ToolChecks.json").write_text(json.dumps(audit, indent=2) + "\n")
