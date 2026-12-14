"""Controlled mechanism samples, metres, Unreal roll/pitch/yaw in degrees."""

from pathlib import Path
import sys
from math import sin, cos, pi, radians, degrees

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Residence"))
from travel import count, shutter

shots = [
    ("Readback", (-9, -68, 129), (20, -153, 114), 30),
    ("Keys", (68, -52, 118), (25, -97, 77), 32),
    ("BenchTest", (257, 11, 130), (313, 30, 96), 24),
    ("Strike", (139, 465, 143), (0, 421, 124), 36),
    ("Landing", (-49, 312, 63), (0, 476, 31), 40),
    ("Confirmation", (24, 390, 30), (0, 451, 14), 54),
    ("Unlatched", (15, 395, 86), (0, 480, 30), 37),
    ("Parcel", (-169, -137, 119), (-186, -82, 42), 44),
    ("HalfOnTheLid", (-158, -161, 106), (-186, -79, 55), 38),
    ("Restored", (-200, -148, 109), (-186, -82, 46), 48),
    ("Serving", (-166, -154, 91), (-185, -83, 51), 48),
]
N = len(shots)
duration = 108
end = N + duration
hub = [(s * 0.371, t * 0.198, -0.04) for s in (-1, 1) for t in (-1, 1)]


def ease(x):
    x = min(1, max(0, x))
    return x * x * (3 - 2 * x)


def path(f):
    t = (f - 12) / 24
    if t < 0:
        return (0.0, 4.117 - 4.25 * t, 1.244 - 0.34 * t, -164 - 15 * ease(-t / 0.5))
    s = min(1, t * 2)
    # lateral roll driven by a skewed bumper impact. End rotation before pad contact.
    return (
        0,
        4.117 + (0.6825 * (2 * min(1, t / 0.78) - min(1, t / 0.78) ** 2)),
        1.244 + 0.284 * s - 1.368 * s * s,
        -164 * (1 - min(1, s / 0.95)) ** 1.34,
    )


def xyz(p, off):
    x, y, z, a = p
    X, Y, Z = off
    A = radians(a)
    return (x + X * cos(A) - Z * sin(A), y + Y, z + Z * cos(A) + X * sin(A))


def props(f):
    still = f < N
    k = 12 if f == 3 else 85 if still else f - N
    q = path(k)
    release = float(still and f >= 6)
    output = {
        n: (*q[:3], 0, q[3], 0) for n in ["Fleet", "Bruised", "Receipt", "Dispatch"]
    }
    for s, n in [(-1, "Left"), (1, "Right")]:
        output[n + "Catch"] = (
            *xyz(q, (s * (0.189 + 0.035 * release), 0, 0.108)),
            0,
            q[3],
            0,
        )
    if k > 26:
        age = (k - 26) / 24 if not still else 2.7
        h = 0.78 * min(1, 0.47 * age + 0.02)
        output["Wisp"] = (-0.382, 4.601, 0.19 + h / 2, 0, 0, 0, 0.51, 0.44, h)
    else:
        output["Wisp"] = (-0.382, 4.601, 0.192, 0, 0, 0, 0.51, 0.44, 0.004)
    for j, p in enumerate(hub):
        spin = min(k, 12) * 44 + (
            (k - 12) * 23 * (1 - (k - 12) / 24)
            if 12 < k < 24
            else 138
            if k >= 24
            else 0
        )
        if j == 0:
            for t in (29, 42, 68, 81, 97):
                spin += 24 * ease((k - t) / 3) - 18 * ease((k - t - 3) / 5)
        # The fan rotates in its own tilted housing, then the craft rolls.
        bent = j == 0 and k >= 13
        pos = (-0.371, -0.198, -0.014) if bent else p
        bank = q[3] + (-11.31 if bent else 0)
        from math import asin, atan2

        w = radians((1 if j in (0, 3) else -1) * spin)
        a = radians(bank)
        pitch = asin(sin(a) * cos(w))
        roll = atan2(sin(a) * sin(w), cos(a))
        yaw = atan2(sin(w), cos(a) * cos(w))
        output["Fan " + str(j)] = (
            *xyz(q, pos),
            degrees(roll),
            degrees(pitch),
            degrees(yaw),
        )
    # Box is upright in flight, inverted in the carrier. Lift vertically
    # between detents, then reorient only once clear of the aircraft.
    meal = still and f >= 7
    plate = (
        (-1.86, -0.824, 0.4125)
        if meal
        else xyz(q, (0, 0, 0.1065 + (0.147 if release else 0)))
    )
    pitch = 0 if meal else q[3] + 180
    tilt = 104 if meal and f > 7 else 0
    output["Carton"] = output["Seven"] = (*plate, 0, pitch, 0)
    output["Crease"] = (*xyz((*plate, pitch), (0, 0.164, 0.051)), tilt, pitch, 0)
    output["Slice"] = (
        (*plate, 0, pitch, 0) if f != 10 else (-1.873, -0.859, 0.523, 0, 0, 0)
    )
    spill = plate
    if f == 8:
        # Half the cheese comes back up on the inner face of the lid.
        a = radians(tilt)
        delta = 0.05018 - 0.02482
        spill = (
            plate[0],
            plate[1] + 0.164 * (1 - cos(a)) + sin(a) * (delta - 0.051),
            plate[2] + 0.051 + 0.164 * sin(a) + cos(a) * (delta - 0.051),
        )
    elif not (f in [9, 10]) and k >= 22:
        spill = xyz((*plate, pitch), (0, 0, 0.02535 * ease((k - 22) / 3)))
    output["Spill"] = (*spill, tilt if f == 8 else 0, pitch, 0)
    for j in range(count):
        x, y, z, r = shutter(j, ease((k - 35) / 46))
        output["Shutter %02d" % j] = (x, y, z, degrees(r), 0, 0)
    output["Space"] = (0.059, -0.901, 0.776 - (0.003 if f == 1 else 0), 0, 0, 0)
    output["Trackball"] = (0.499, -0.954, 0.779, 17 if f == 1 else 0, 0, 0)
    output["IndexRing"] = (3.059, 0.152, 0.91, 0, 0, 22.5 if f == 2 else 0)
    output["TestButton"] = (2.937, 0.295, 0.841 - (0.005 if f == 2 else 0), 0, 0, 0)
    return output
