"""Correct the diagnostic bench spill before applying the inherited print curve."""

import numpy as np
import cv2
from blocking import shots

# Amounts are held across each shot, no per-frame automatic balance.
strengths = {
    "Workshop": [0.36, 0, 0, 1, 0.48, 1, 0, 1, 0, 0.55, 0, 0, 1, 0, 0.32, 0],
    "Delivery": [0.36, 0, 0, 0, 1, 0.73, 0.65, 0.53, 0.68, 0.23, 0, 0.08],
    "Supper": [
        0,
        0.08,
        0.02,
        0.21,
        0.18,
        0.37,
        0,
        0,
        0,
        0,
        0,
        0,
        0,
        0,
        0,
        0,
        0,
        0,
        0,
        0,
        0,
    ],
}


def correction(rgb, part, i):
    assert len(strengths[part]) == len(shots[part])
    k = sum(round(x[0] * 24) <= i for x in shots[part]) - 1
    amount = strengths[part][k]
    if not amount:
        return rgb
    # Smooth nearly neutral midtones under fluorescent work lights. Reject the
    # dark background, blue steel, amber trim and bright status indicators.
    small = cv2.resize(rgb, None, fx=0.25, fy=0.25, interpolation=cv2.INTER_AREA)
    r, g, b = cv2.split(small)
    l = 0.213 * r + 0.715 * g + 0.072 * b
    sat = (np.maximum(np.maximum(r, b), g) - np.minimum(np.minimum(r, b), g)) / (
        l + 0.015
    )
    m = (
        np.clip((l - 0.018) / 0.057, 0, 1)
        * np.clip((0.83 - sat) / 0.55, 0, 1)
        * np.clip((0.98 - l) / 0.56, 0, 1)
    )
    m *= np.clip((g - r) / (0.5 * l + 0.008) + 1.04, 0, 1)
    m = cv2.resize(cv2.GaussianBlur(m, (7, 7), 1.2), (rgb.shape[1], rgb.shape[0]))
    return rgb * (
        1 + m[..., None] * np.array([0.31, -0.131, -0.09], np.float32) * amount
    )
