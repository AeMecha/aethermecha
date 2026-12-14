"""One running deck with an interior and a corridor perspective. All times are film times."""

from audio import sound, raw
from blocking import parts
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
import numpy as np, subprocess as sp


def pcm(glob):
    (p,) = raw.glob(glob)
    return np.frombuffer(
        sp.check_output(
            [
                "ffmpeg",
                "-v",
                "error",
                "-i",
                str(p),
                "-ac",
                "2",
                "-ar",
                "48000",
                "-f",
                "f32le",
                "-",
            ]
        ),
        np.float32,
    ).reshape(-1, 2)


def save(k, y):
    assert abs(y).max() < 1.0
    wavfile.write(sound / (k + ".wav"), 48000, np.int16(y * 32767))


def stems():
    for key, name in (("Teeth", "TOOLHand*"), ("Pawl", "FOLYProp*")):
        y = pcm(name)
        wet = np.pad(y, ((950, 0), (0, 0)))[: len(y)]
        save(key, (y + 0.14 * wet) * [0.66, 0.95])
    start = 196 * 2000
    total = sum(parts.values()) * 2000
    x = pcm("Warehouse*")[: total - start]
    y = np.zeros((total, 2))
    y[start:] = sosfilt(
        butter(2, [81, 9650], fs=48000, btype="bandpass", output="sos"), x, axis=0
    )
    wall = sosfilt(butter(2, 380, fs=48000, output="sos"), y, axis=0)
    early = np.zeros_like(y)
    for d, k in [
        (753, 0.21),
        (1429, 0.153),
        (2153, 0.09),
        (3126, 0.055),
        (4194, 0.029),
    ]:
        early[d:] += y[:-d, ::-1] * k
    t = np.arange(total) / 48000

    def env(*points):
        return np.interp(t, *np.transpose(points))[:, None]

    through = env(
        (38.2, 0),
        (38.54, 0.97),
        (39.93, 0.97),
        (40.26, 0),
        (50.1, 0),
        (51, 0.24),
        (52.2, 0.55),
        (53.4, 0.87),
        (60.4, 0.87),
        (61.9, 0.12),
        (63, 0),
    )
    pan = env(
        (0, 0),
        (9, 0.04),
        (11, -0.27),
        (18, -0.27),
        (23, 0),
        (31, 0.06),
        (41, -0.22),
        (47, -0.08),
        (53, 0),
        (62, 0.13),
        (90, 0.16),
        (94, 0),
    )
    gain = env(
        (0, 0.235),
        (10, 0.235),
        (14, 0.176),
        (21, 0.145),
        (28, 0.130),
        (31.9, 0.082),
        (42, 0.082),
        (47, 0.132),
        (55, 0.104),
        (63, 0.123),
        (68, 0.084),
        (78, 0.091),
        (80, 0.119),
        (83, 0.089),
        (92, 0.088),
        (94, 0.112),
        (96.5, 0),
    )
    out = (
        (
            (0.69 * y + 0.31 * y.mean(1, keepdims=True) + early) * (1 - through)
            + wall * 0.42 * through
        )
        * gain
        * np.hstack((1 - pan, 1 + pan))
    )
    i = 0
    for name, count in parts.items():
        j = i + count * 2000
        save("Deck" + name, out[i:j])
        i = j


if __name__ == "__main__":
    stems()
