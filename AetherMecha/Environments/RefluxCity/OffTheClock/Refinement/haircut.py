"""Extend the cloud groom's original part and bangs down to the off-duty collar."""

from pathlib import Path

here = Path(__file__).resolve().parent
code = (
    here.parents[1] / "OpeningDream/Authoring/Grooms/CloudWind/feather_jay.py"
).read_text()
start, last_stage = code.split("p=np.concatenate(points);")
exec(start)
# Woven second layer around the roots. Preserve the eye line of the fringe.
for band in range(148):
    n = 75
    az = (band + rng.random((n, 1))) / 148.0
    around = az - 0.047 * (1 - t) ** 2
    root = 0.017 * rng.random((n, 1))
    front = np.cos((az - 0.5) * np.pi * 2)
    stop = 0.997 - 0.095 * np.maximum(front, 0)
    p = sample(cap, root + (stop - root) * t, around, True)
    p += radial(p) * (0.0007 + 0.0011 * np.sin(t * np.pi))[..., None]
    write(p, 0.030)
# Comb rear part across the crown outward until it meets the nape.
for band in range(100):
    n = 89
    az = (band + rng.random((n, 1))) / 100 * 0.68 - 0.34
    along = 0.015 + t * rng.uniform(0.54, 0.83, (n, 1))
    p = sample(cap, along, az + 0.051 * (1 - t) ** 2, True)
    p += (
        radial(p)
        * (
            0.017
            + 0.006 * np.sin(t * np.pi)
            + rng.uniform(-0.002, 0.002, (n, 1))
            - 0.009 * t
        )[..., None]
    )
    write(p, 0.024)
# Nape curls turn in from the parietal ridge. Feather outward just above the collar.
for layer in range(3):
    for band, a in enumerate(np.linspace(-1.94, 1.94, 49)):
        n = 99 if layer < 2 else 62
        s = a + rng.normal(0, 0.035, (n, 1))
        lane = rng.normal(0, 0.0015, (n, 1))
        high = (
            0.010 * np.sin(1.92 * band + layer)
            + 0.018 * layer
            + 0.025 * (abs(a) / 1.94) ** 3
        )
        endz = 1.511 + high + lane * 1.44
        u = np.minimum(t * rng.normal(0.998, 0.022, (n, 1)), 1.025)
        curl = 0.007 * np.cos(1.13 * band + layer)
        b = s + 0.073 * np.sin(np.pi * u) + 0.08 * curl * u * 100

        def spline(a, b, c, d):
            return (
                a * (1 - u) ** 3
                + 3 * b * u * (1 - u) ** 2
                + 3 * c * u**2 * (1 - u)
                + d * u**3
            )

        rx = (
            spline(0.07, 0.139, 0.092, 0.058 + curl + 0.007 * layer)
            + 0.004 * layer
            + lane
        )
        ry = (
            spline(0.069, 0.164, 0.127, 0.079 + curl + 0.007 * layer)
            + 0.004 * layer
            + lane
        )
        p = np.stack(
            [
                rx * np.sin(b),
                ry * np.cos(b) + 0.008 + 0.014 * u**2,
                spline(1.718, 1.677, 1.566, endz),
            ],
            -1,
        )
        write(p, 0.023 - 0.0017 * layer)
exec("p=np.concatenate(points);" + last_stage)
