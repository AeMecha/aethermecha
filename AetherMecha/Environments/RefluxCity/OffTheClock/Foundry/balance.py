"""Correct the diagnostic bench spill before applying the inherited print curve."""

import numpy as np
import cv2
from blocking import shots

# Amounts are held across each shot, no per-frame automatic balance.
strengths = {
    "Workshop": [0.36, 0, 0, 0, 0.48, 0.4, 0.37, 0.68, 0.36, 0, 0.55, 0, 0, 0, 0.32, 0],
    "Delivery": [0.36, 0, 0, 0, 1, 0.73, 0.65, 0.53, 0.92, 0.23, 0, 0.08],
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
    ],
}


def correction(rgb, part, i):
    assert len(strengths[part]) == len(shots[part])
    k = sum(round(x[0] * 24) <= i for x in shots[part]) - 1
    amount = strengths[part][k]
    if not amount:
        return rgb
    if part == "Delivery":
        # Broad cyan corridor reflections pass over skin and glass. Compress
        # the neutral highlights in scene linear without dimming shadow detail.
        r, g, b = cv2.split(rgb)
        lum = 0.21 * r + 0.72 * g + 0.07 * b
        chroma = (np.maximum.reduce([r, g, b]) - np.minimum.reduce([r, g, b])) / (
            lum + 0.02
        )
        gate = np.clip((lum - 0.135) / (0.14 + lum), 0, 1) * np.clip(
            (0.88 - chroma) / 0.53, 0, 1
        )
        rgb = rgb * (1 - (gate * 0.70 * min(1.0, amount * 2.3))[..., None])
        if k == 8:
            # Offset the cool spill locally in the high mids of this insert.
            # Sample the larger pool of incident light, leaving texture and
            # the indicator edge intact. Reject highly saturated cyan LED.
            proxy = cv2.GaussianBlur(
                cv2.resize(rgb, (160, 90), interpolation=cv2.INTER_AREA), (5, 5), 1.25
            )
            red, green, blue = cv2.split(proxy)
            y = 0.21 * red + 0.72 * green + 0.07 * blue
            cool = (blue - red) / (y + 0.025)
            selection = np.clip((y - 0.014) / 0.054, 0, 1) * np.clip(
                (1.62 - cool) / 0.63, 0, 1
            )
            skin = cv2.resize(
                selection, (rgb.shape[1], rgb.shape[0]), interpolation=cv2.INTER_LINEAR
            ) * np.clip((1.42 - chroma) / 0.45, 0, 1)
            rgb = rgb * (
                1 + skin[..., None] * np.array([-0.179, -0.612, -0.711], np.float32)
            )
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
    rgb = rgb * (
        1 + m[..., None] * np.array([0.134, -0.205, -0.166], np.float32) * amount
    )

    if part == "Workshop" and k in (4, 5, 6, 7, 8, 10):
        # The green return from the bench in the middle of the yellow/orange
        # band survives the skin material adjustment. Preserve cyan reflections
        # and the saturated amber indicators. Use a soft, exposure-relative key.
        r, g, b = cv2.split(rgb)
        y = 0.213 * r + 0.715 * g + 0.072 * b

        def fade(z):
            f = np.clip(z, 0, 1)
            return f * f * (3 - 2 * f)

        d = y + 0.01
        gate = fade((y - 0.016) / 0.035) * fade((0.85 - y) / 0.32)
        gate *= fade((g - b) / d / 0.19) * fade((r - b) / d / 0.20)
        gate *= fade((b / d - 0.22) / 0.21) * fade((1.55 - r / d) / 0.30)
        bias = np.maximum(g - 0.475 * r - 0.235 * b, 0)
        amount = cv2.GaussianBlur(gate * np.minimum(bias / d, 0.36), (5, 5), 1.05)
        rgb = rgb + (amount * y)[..., None] * np.array([0.37, -0.68, 0.34], np.float32)
    return rgb
