import c3d, sys, numpy as np

r = c3d.Reader(open(sys.argv[1], "rb"))
markers = [s.strip().split(":")[-1] for s in r.point_labels]
frames = np.array([p.copy() for _, p, _ in r.read_frames()])


def get(*ns):
    d = frames[:, [markers.index(n) for n in ns]]
    d[d[:, :, 3] < 0] = np.nan
    return np.nanmean(d[:, :, :3], axis=1)


hip = get("LFWT", "RFWT", "LBWT", "RBWT")
front = get("LFWT", "RFWT") - get("LBWT", "RBWT")
shoulder = get("LSHO", "RSHO") - hip


def bend(v):
    return np.degrees(
        np.arctan2(
            (v[:, :2] * front[:, :2]).sum(1) / np.linalg.norm(front[:, :2], axis=1),
            v[:, 2],
        )
    )


# CMU 14_31. Export only normalized pelvis motion and sagittal torso lean.
# Use python -O because c3d 0.6 rejects the unused analog header of this file.
from scipy.ndimage import gaussian_filter1d
import json

if frames.shape != (2094, 330, 5) or r.point_rate != 120 or not np.isfinite(hip).all():
    raise ValueError("Wrong optical take")
out = {}
for event, a, b in [("sit", 1130, 1355), ("rise", 1735, 1945)]:
    h = gaussian_filter1d(hip[a:b:3, 2], 2)
    pitch = gaussian_filter1d(bend(shoulder)[a:b:3], 2)
    out[event] = np.array([(h - h.min()) / np.ptp(h), pitch]).round(5).tolist()
open("Chair.json", "w").write(json.dumps(out) + "\n")
