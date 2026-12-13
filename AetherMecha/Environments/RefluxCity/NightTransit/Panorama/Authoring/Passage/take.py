"""Pressure House 09. Position in Upper Line world centimetres, authored clock at 24 fps."""

FIRST, MID, LAST = 271, 340, 408
ORIGIN = (13300, 729, -14.95)


def pose(frame):
    u = (frame - FIRST) / (LAST - FIRST)

    def cubic(a, b, c, d):
        v = 1 - u
        return a * v**3 + 3 * b * v * v * u + 3 * c * u * u * v + d * u**3

    return (
        cubic(13950, 14580, 14890, 14950),
        cubic(-1345, -2335, -4990, -5675),
        cubic(520, 627, 1027, 1150),
        cubic(0.35, -0.25, -1.9, 0.37),
        cubic(117, 109, 84, 81.4),
        26.5,
        cubic(1520, 2340, 5100, 5800),
    )


def rotor(f):
    # Constant speed loaded impeller. 14 blades, 4.35 deg/frame at 24 fps.
    return (f - FIRST) * 4.35 + 8.3
