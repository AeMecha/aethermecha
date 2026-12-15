"""One continuous alley recording, split at the Delivery/Supper frame boundary."""

import subprocess as sp
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
from scipy.interpolate import PchipInterpolator
from source import master, home, film, scratch


def wind():
    (path,) = (home / "Recordings").glob("WINDTurb*.mp3")
    rate = 48000
    samples = np.frombuffer(
        sp.check_output(
            [
                "ffmpeg",
                "-v",
                "error",
                "-i",
                path,
                "-ar",
                str(rate),
                "-ac",
                "2",
                "-f",
                "f32le",
                "-",
            ]
        ),
        np.float32,
    ).reshape(-1, 2)
    # Use the distant whistle as the shutter clears. Stay in the same air over the cut.
    first, cut, last = 888 + 326, 1332, 1332 + 208
    air = samples[rate : rate + 2000 * (last - first)]
    air = sosfilt(butter(2, 38, "highpass", fs=rate, output="sos"), air, axis=0)
    through = sosfilt(butter(2, 780, fs=rate, output="sos"), air, axis=0)

    def env(*pairs):
        f, g = np.array(pairs).T
        return PchipInterpolator(f, g)(np.arange(len(air)) / 2000 + first)[:, None]

    space = env(
        (first, 0),
        (1243, 0.35),
        (1260, 0.95),
        (1275, 1),
        (1475, 0.95),
        (1514, 0.38),
        (last, 0),
    )
    gain = env(
        (first, 0),
        (1232, 0.62),
        (1257, 1.67),
        (1292, 2.05),
        (1328, 1.88),
        (1355, 1.42),
        (1471, 1.47),
        (1494, 1.19),
        (1520, 0.39),
        (last, 0),
    )
    wind = np.rint((through + (air - through) * space) * gain * 32768).astype(np.int32)
    assert abs(wind).max() < 32767
    for a, b, k in [(first, cut, "AlleyIn"), (cut, last, "AlleyOut")]:
        wavfile.write(
            home / "Sound" / (k + ".wav"),
            rate,
            wind[(a - first) * 2000 : (b - first) * 2000].astype(np.int16),
        )
    sr, base = 48000, master()
    assert sr == rate and base.dtype == np.int16
    preview = base[49 * rate : 65 * rate].astype(np.int32)
    preview[first * 2000 - 49 * rate : last * 2000 - 49 * rate] += wind
    assert abs(preview).max() <= 32767
    print(
        "Alley peak, wind RMS, dB",
        20
        * np.log10(
            np.array([abs(preview).max(), np.mean(wind.astype(float) ** 2) ** 0.5])
            / 32768
        ),
    )
    wavfile.write(scratch / "Alley.wav", rate, preview.astype(np.int16))
    sp.run(
        [
            "ffmpeg",
            "-y",
            "-v",
            "error",
            "-ss",
            "49",
            "-t",
            "16",
            "-i",
            film / "Meridian/Off_the_Clock.mp4",
            "-i",
            scratch / "Alley.wav",
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-c:v",
            "libx264",
            "-crf",
            "13",
            "-preset",
            "fast",
            "-c:a",
            "aac",
            "-b:a",
            "320k",
            "-movflags",
            "+faststart",
            film / "Aside/Alley.mp4",
        ],
        check=True,
    )


if __name__ == "__main__":
    wind()
