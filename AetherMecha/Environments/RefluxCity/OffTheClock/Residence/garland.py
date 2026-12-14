"""Flexible twin wire and push-on ceramic sockets on small metal clips."""

from random import Random

random_light = Random(107)


def run_lights(chain, gaps, qty):
    for i in range(len(chain) - 1):
        left, right = map(V, chain[i : i + 2])

        def at(t):
            return left.lerp(right, t) - Z * gaps[i] * (4 * t * (1 - t))

        for k in [-1, 1]:
            pipe(
                [
                    at(j / 52)
                    + V((0, 0.00145 * k * cos(0.54 * j), 0.00145 * k * sin(0.54 * j)))
                    for j in range(53)
                ],
                0.0016,
                "Black",
                6,
            )
        for p in [left, right]:
            hoop(p, Y, Z, 0.008, 0.002, "Zinc")
            b(p + Z * 0.008, (0.031, 0.012, 0.009), "Cast")
        for j in range(qty[i]):
            t = (0.5 + j + random_light.uniform(-0.18, 0.18)) / qty[i]
            p = at(t)
            d = V(
                (
                    random_light.uniform(-0.31, 0.31),
                    random_light.uniform(-0.19, 0.19),
                    -1,
                )
            ).normalized()
            reach = random_light.uniform(0.012, 0.043)
            c(p, p + d * reach, 0.0022, "Welt", 7)
            o = p + d * reach
            spindle(
                o,
                d,
                [(0, 0.005), (0.007, 0.009), (0.018, 0.009), (0.02, 0.008)],
                "Frame",
                10,
            )
            c(o + d * 0.016, o + d * 0.018, 0.0095, "Copper", 10)
            mat = random_light.choice(
                ["TeaLight", "TeaLight", "Opal", "Violet", "Opal", "TeaLight"]
            )
            scale = random_light.uniform(0.83, 1.08)
            pos = o + d * 0.019
            spindle(
                pos,
                d,
                [
                    (q * scale, r * scale)
                    for q, r in [
                        (0, 0.006),
                        (0.005, 0.008),
                        (0.011, 0.009),
                        (0.017, 0.008),
                        (0.023, 0.006),
                        (0.026, 0.003),
                        (0.027, 0.001),
                    ]
                ],
                mat,
                14,
            )
            bulbs.append((list(pos + d * 0.013), mat))


run_lights(
    [
        (-3.265, -2.594, 2.161),
        (-2.369, -2.599, 2.099),
        (-1.915, -2.567, 2.211),
        (-0.696, -2.554, 2.237),
        (-0.473, -2.79, 2.069),
        (0.587, -2.788, 2.071),
    ],
    [0.106, 0.058, 0.095, 0.03, 0.146],
    [6, 3, 7, 2, 7],
)
run_lights(
    [(-3.168, -2.583, 1.69), (-2.31, -2.581, 1.701), (-1.899, -2.562, 1.686)],
    [0.099, 0.046],
    [6, 3],
)
run_lights(
    [
        (-0.215, -1.815, 2.301),
        (0.605, -1.813, 2.286),
        (1.234, -1.782, 2.15),
        (1.393, -0.622, 2.212),
    ],
    [0.157, 0.105, 0.157],
    [6, 4, 7],
)
# Wind down the column, in the blind space beside the meter, to the little switch
beampts = [
    (1.393, -0.622, 2.212),
    (1.39, -0.54, 2.114),
    (1.711, -0.54, 2.003),
    (1.717, -0.864, 1.906),
    (1.392, -0.873, 1.827),
    (1.389, -0.548, 1.681),
    (1.707, -0.54, 1.58),
    (1.711, -0.868, 1.463),
    (1.393, -0.879, 1.324),
    (1.393, -0.553, 1.178),
]
run_lights(beampts, [0.018] * 9, [1] + [2] * 8)
wire(
    [
        (1.393, -0.553, 1.178),
        (1.394, -0.533, 1.124),
        (1.411, -0.696, 0.602),
        (1.402, -0.685, 0.415),
    ],
    0.003,
    "Black",
)
b((1.393, -0.687, 0.422), (0.027, 0.071, 0.106), "Frame")
b((1.378, -0.687, 0.422), (0.009, 0.032, 0.042), "Spare")
for x, y, z in [
    (-3.265, -2.594, 2.161),
    (-2.369, -2.599, 2.099),
    (-1.915, -2.567, 2.211),
    (-0.696, -2.554, 2.237),
    (-0.473, -2.79, 2.069),
    (0.587, -2.788, 2.071),
    (1.234, -1.782, 2.15),
]:
    c((x, y, z), (x, y - 0.153, z), 0.006, "Cast")
wire([(-3.265, -2.594, 2.161), (-3.281, -2.571, 1.713), (-3.168, -2.583, 1.69)], 0.003)
wire(
    [(-1.899, -2.562, 1.686), (-1.914, -2.543, 1.533), (-1.994, -2.712, 1.421)], 0.0026
)
part("Fairylights", 0)
