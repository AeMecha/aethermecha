"""Truck-side valve block. Socket coordinates are the open rim in cm."""


def ratchet(xyz, step, key, xform):
    def s(i, j):
        return step(i / 24, j / 24)

    def curve(*pts):
        return key(*[(f / 24, v) for f, v in pts])

    travel = s(288, 306) - s(432, 448)
    z = curve(
        (280, 85.4),
        (289, 100.6),
        (300, 104.2),
        (307, 98.8),
        (313, 95.43),
        (424, 95.43),
        (432, 103.6),
        (439, 104),
        (446, 97),
        (453, 85.4),
    )
    seat = xyz(301 + 13 * travel, -24.5 + 0.5 * travel, z)
    load = -32 * s(316, 342) - 18 * s(383, 408)
    reset = 30 * s(346, 377) + 20 * s(411, 418)
    yaw = -93 - 2 * travel + load + reset
    xform("Adjuster", xyz(314, -24, 95.3), y=load)
    xform("Socket", seat, y=load)
    xform("Ratchet", seat, y=yaw)


def grasp(t, wave):
    return wave(10.43, 11.36, 19.22, 20.05), wave(11.27, 11.61, 18.94, 19.23)


def swivel(t, wave):
    return (
        17
        + 25 * wave(10.32, 10.96, 12.16, 13.31)
        + 24 * wave(17.56, 18.41, 19.26, 19.94)
    )
