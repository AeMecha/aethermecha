"""Sectional door position along a manufactured guide. Coordinates in m."""

from math import pi, sin, cos

count = 16
pitch = 0.144
seal = 0.0205
track_y = 3.69
radius = 0.46
bend = 2.505
stroke = 2.171


def shutter(i, opening):
    assert 0 <= opening <= 1 and 0 <= i < count
    s = seal + (i + 0.5) * pitch + stroke * opening - bend
    angle = min(pi / 2, max(0, s / radius))
    return (
        0,
        track_y + radius * (1 - cos(angle)) + max(0, s - radius * pi / 2),
        bend + min(0, s) + radius * sin(angle),
        angle,
    )
