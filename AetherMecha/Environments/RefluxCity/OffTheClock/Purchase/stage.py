from pathlib import Path
import sys, gzip, json
import numpy as np

root = Path(__file__).resolve().parent
sys.path[:0] = [str(root.parent / "Accord"), str(root.parent / "Meridian")]
import space as a
from space import p
from measure import mark
from scipy.spatial.transform import Rotation as R

raw = a.raw.parent / "Purchase"
original = a.read("Aside")
a.pose(original)


def at(b):
    return mark(b)


def bend(s):
    w = at(s + "_Hand")
    v = p.unit(w - at(s + "_LowerArm"))
    d = p.unit(at(s + "_Middle1") - w)
    return np.rad2deg(np.arccos((v * d).sum(1).clip(-1, 1)))


def survey(ids):
    print(
        "frame       Lhand          Rhand     LB RB    L elbow       R elbow           Lidx      Ridx"
    )
    for i in ids:
        print(
            i,
            *(np.rint(at(n)[i]).astype(int) for n in ("L_Hand", "R_Hand")),
            round(bend("L")[i]),
            round(bend("R")[i]),
            *(
                np.rint(at(n)[i]).astype(int)
                for n in ("L_LowerArm", "R_LowerArm", "L_Index3_end", "R_Index3_end")
            ),
        )
