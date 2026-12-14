"""VRoid hand library. Angles in the actor's unposed anatomical axes.
Rows from index through little finger, then thumb. First three columns
are flexion angles. Last two are metacarpal spread and thumb opposition.
"""

import numpy as np

digits = ("Index", "Middle", "Ring", "Little", "Thumb")
poses = {
    "ready": [
        (15, 28, 19, -3, 0),
        (18, 33, 18, 0, 0),
        (20, 36, 18, 2, 0),
        (25, 42, 22, 4, 0),
        (12, 19, 13, -25, 32),
    ],
    "wrench": [
        (36, 57, 32, 0, 0),
        (42, 58, 33, 0, 0),
        (45, 60, 34, 1, 0),
        (45, 61, 32, 2, 0),
        (32, 42, 57, -38, 38),
    ],
    "scroll": [
        (10, 24, 14, -3, 0),
        (13, 23, 17, 3, 0),
        (22, 32, 22, 4, 0),
        (29, 40, 22, 6, 0),
        (22, 36, 17, -27, 25),
    ],
    "rest": [
        (15, 29, 15, -3, 0),
        (19, 34, 16, 0, 0),
        (21, 37, 17, 1, 0),
        (27, 47, 24, 3, 0),
        (9, 16, 14, -17, 19),
    ],
    "type": [
        (14, 55, 28, -3, 0),
        (16, 59, 27, -2, 0),
        (17, 54, 26, 1, 0),
        (17, 49, 24, 4, 0),
        (18, 32, 12, -32, 26),
    ],
    "switch": [
        (12, 28, 14, 3, 0),
        (34, 72, 38, -2, 0),
        (41, 78, 43, -1, 0),
        (46, 81, 47, -2, 0),
        (27, 34, 21, -25, 41),
    ],
    "release": [
        (5, 17, 10, 1, 0),
        (22, 65, 41, 0, 0),
        (30, 72, 40, 0, 0),
        (31, 75, 41, -1, 0),
        (33, 39, 21, -29, 37),
    ],
    "dial": [
        (12, 52, 29, 4, 0),
        (15, 56, 30, 0, 0),
        (26, 56, 26, -1, 0),
        (35, 61, 30, -2, 0),
        (17, 29, 20, -9, 32),
    ],
    "side": [
        (3, 6, 4, 0, 0),
        (4, 6, 5, -1, 0),
        (6, 9, 7, -2, 0),
        (10, 11, 8, -3, 0),
        (7, 10, 14, -5, 8),
    ],
    "support": [
        (4, 6, 5, 0, 0),
        (5, 12, 7, 0, 0),
        (8, 24, 14, -1, 0),
        (12, 28, 18, -1, 0),
        (6, 12, 12, -8, 11),
    ],
    "lip": [
        (6, 21, 12, -3, 0),
        (10, 27, 14, 0, 0),
        (14, 37, 21, 1, 0),
        (19, 43, 26, 1, 0),
        (7, 12, 10, -8, 9),
    ],
    "food": [
        (4, 13, 10, 2, 0),
        (6, 18, 9, 0, 0),
        (8, 23, 12, -1, 0),
        (14, 33, 18, -2, 0),
        (4, 15, 12, -10, 10),
    ],
}


def articulate(orient, n, sg, t, changes, pressure=0):
    joint = np.broadcast_to(poses["rest"], (len(t), 5, 5)).astype(float)
    for label, k in changes:
        joint += (poses[label] - joint) * np.asarray(k).reshape(-1, 1, 1)
    for idx, fi in enumerate(digits):
        a, b, c, s, op = joint[:, idx, :].T
        force = np.interp(t - idx * 0.036, t, pressure + t * 0)
        if changes[-1][0]=="release":
            force += .26*np.sin(3.1*t-idx*.39)+.13*np.sin(4.57*t+.26*idx)
        orient(
            n + fi + "1",
            op if idx == 4 else 0,
            sg * (a + (3.1 + 0.45 * idx) * force),
            sg * s,
        )
        orient(n + fi + "2", 0, sg * (b + 6 * np.interp(t - 0.032, t, force)))
        orient(n + fi + "3", 0, sg * (c + 3.8 * np.interp(t - 0.052, t, force)))
