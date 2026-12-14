"""VRoid hand library. Angles in the actor's unposed anatomical axes.
Rows from index through little finger, then thumb. First three columns
are flexion angles. Last two are metacarpal spread and thumb opposition.
"""

import numpy as np

digits = ("Index", "Middle", "Ring", "Little", "Thumb")
poses = {
    "rest": [
        (14, 24, 12, -3, 0),
        (17, 31, 15, 0, 0),
        (21, 37, 17, 1, 0),
        (26, 43, 23, 3, 0),
        (5, 9, 11, -14, 12),
    ],
    "type": [
        (9, 42, 19, -3, 0),
        (11, 47, 19, -2, 0),
        (10, 44, 20, 1, 0),
        (12, 39, 19, 4, 0),
        (4, 7, 10, -27, 2),
    ],
    "switch": [
        (9, 17, 8, 3, 0),
        (4, 63, 32, -2, 0),
        (8, 70, 35, -2, 0),
        (13, 73, 36, -4, 0),
        (8, 11, 12, -14, 19),
    ],
    "dial": [
        (9, 39, 21, 4, 0),
        (11, 41, 24, 0, 0),
        (15, 42, 22, -2, 0),
        (17, 43, 24, -3, 0),
        (9, 13, 11, -12, 13),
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
        force = np.interp(t - idx * 0.023, t, pressure + t * 0)
        orient(n + fi + "1", op if idx == 4 else 0, sg * (a + 2.8 * force), sg * s)
        orient(n + fi + "2", 0, sg * (b + 4 * force))
        orient(n + fi + "3", 0, sg * (c + 2 * force))
