"""Seat on the aft hub. Time in frames. z datum at socket mouth."""


def ratchet(xyz, step, key, xform):
    def ramp(i, j):
        return step(i / 24, j / 24)

    lift = ramp(281, 298) - ramp(432, 446)
    high = key(
        *[
            (i / 24, h)
            for i, h in [
                (275, 89.8),
                (289, 100.1),
                (301, 99.5),
                (308, 93.7),
                (313, 91.43),
                (424, 91.43),
                (435, 100.1),
                (442, 100.4),
                (452, 89.8),
            ]
        ]
    )
    seat = xyz(306.8 - 0.9 * lift, 39.2 - 12.9 * lift, high)
    # One-way clutch. Limit free stroke to multiples of five degrees.
    load = -32 * ramp(316, 342) - 18 * ramp(383, 408)
    yaw = -4 * lift + load + 30 * ramp(346, 377) + 20 * ramp(411, 418)
    bolt = xyz(305.9, 26.3, 91.3)
    xform("Adjuster", bolt, y=load)
    xform("Socket", seat, y=load)
    xform("Ratchet", seat, y=yaw)


def grasp(t, wave):
    return wave(10.5, 11.28, 19.14, 19.93), wave(11.22, 11.51, 18.89, 19.13)
