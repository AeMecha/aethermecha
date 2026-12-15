import numpy as np, gzip, json
from pathlib import Path
from scipy.spatial.transform import Rotation as R

D = Path("/mnt/MECHA/UnrealProjects/AetherMecha/Saved/MovieRenders")
d = json.load(gzip.open(D / "Threshold/Carry.json.gz"))
for s in "LR":
    for x in ["UpperArm", "LowerArm", "Hand", "Thumb1", "Middle1", "Index1", "Foot"]:
        q = R.from_quat(np.array(d["bones"]["J_Bip_" + s + "_" + x])[:, 3:])
        delta = np.rad2deg((q[1:] * q[:-1].inv()).magnitude())
        ids = np.argsort(-delta)[:6]
        print(s + x, ids, delta[ids].round(1))
