"""Sample the two camera poses on the Upper Line clock, in cm and degrees."""

from math import atan2, degrees

START, END, MATCH = 264, 420, 408
# X, Y, Z, pitch, yaw, focal length (mm), focus (cm)
CANYON = (10760, 6530, 2030, 2.5, 5.2, 27, 3930)


def flyby(frame):
    # Independent Bezier handles on the camera and its horizontal look target.
    # Start over the signals, ease past the catwalk and brake at the return saddle.
    u = (frame - START) / (END - START)
    if u < 0:
        t = 0.86 * u
    elif u >= 1:
        t = 1.0
    else:
        # Retain the forward pace across the tracks but bring the camera gently
        # to rest. A short deceleration at the end would whip the near column in.
        t = u - 0.14 * u * (1 - u) ** 3 + u**4 * (1 - u)

    def bez(a, b, c, d):
        s = 1 - t
        return s**3 * a + 3 * t * s * s * b + 3 * t * t * s * c + t**3 * d

    x = bez(12100, 10860, 7620, 7058)
    y = bez(970, -640, -4390, -4740)
    z = bez(765, 956, 1225, 1260)
    pitch = bez(-4.0, 3.1, 1.2, -1.45)
    yaw = degrees(
        atan2(bez(1070, 1210, 1460, 1570) - y, bez(14000, 13900, 13800, 13880) - x)
    )
    return (x, y, z, pitch, yaw, 28, bez(1750, 2940, 7750, 8330))
