"""Develop with original supper print. Same source wind and stereo bed across both cuts."""

from pathlib import Path
import sys, subprocess as sp

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent / "Cinder"))
import review_air as rv
from source import master
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, resample_poly
from scipy.interpolate import PchipInterpolator

r = rv.r
cinder = r.raw
r.raw = root = cinder.parent / "Latch"
rv.out = out = rv.out.parent / "Latch"
for d, label in [
    (root / "Return", "SupperReturn"),
    (cinder / "DeliveryAir", "DeliveryAir"),
    (cinder / "SupperAir", "SupperAir"),
    (root.parent / "Meridian/SupperReview", "SupperReview"),
]:
    k = root / label
    if not k.exists() and not k.is_symlink():
        k.symlink_to(d, target_is_directory=True)


def mix():
    t = np.arange(360 * 2000) / 2000

    def env(*pairs):
        x, y = np.array(pairs).T
        return PchipInterpolator(x, y)(t.clip(x[0], x[-1]))[:, None]

    src = here.parent / "Meridian/Sound"

    def read(name):
        sr, a = wavfile.read(src / (name + ".wav"))
        assert sr == 48000
        return a.astype(float)

    body = master()[1332 * 2000 :][: len(t)].astype(float)
    # The lid conversation belongs to the next camera setup.
    body[334 * 2000 :] = (
        read("RoomSupper")[334 * 2000 : len(t)]
        + read("DeckSupper")[334 * 2000 : len(t)]
    )
    (wind,) = (here.parent / "Aside/Recordings").glob("WINDTurb*.mp3")
    air = np.frombuffer(
        sp.check_output(
            [
                "ffmpeg",
                "-v",
                "error",
                "-i",
                wind,
                "-ar",
                "48000",
                "-ac",
                "2",
                "-f",
                "f32le",
                "-",
            ]
        ),
        np.float32,
    ).reshape(-1, 2)
    air = sosfilt(
        butter(2, 38, "highpass", fs=48000, output="sos"), air[48000:], axis=0
    )
    through = sosfilt(butter(2, 780, fs=48000, output="sos"), air, axis=0)

    def portion(a):
        return a[236000 : 236000 + len(t)]

    hf = env(
        (0, 1),
        (143, 0.95),
        (180, 0.58),
        (215, 0.43),
        (267, 0.41),
        (291, 0.27),
        (309, 0.03),
        (312, 0),
    )
    gain = env(
        (0, 1.88),
        (23, 1.42),
        (139, 1.47),
        (162, 1.19),
        (202, 0.88),
        (260, 0.78),
        (294, 0.57),
        (309, 0.4),
        (312, 0.16),
        (329, 0.065),
        (360, 0.03),
    )
    air = np.rint((portion(through) + portion(air - through) * hf) * gain * 32768)
    room = env((90, 0), (130, 1))
    old = wavfile.read(here.parent / "Aside/Sound/AlleyOut.wav")[1]
    air[: len(old)] += np.rint((1 - room[: len(old)]) * (old - air[: len(old)]))
    body += air + read("DeckSupper")[: len(t)] * env(
        (176, 0), (245, -0.15), (302, -0.11), (318, 0.31), (344, 0.39), (360, 0.39)
    )
    servo = read("Servo")
    # Reuse the drive with a lower pitch on descent. The last latch comes
    # from the initial solenoid noise, filtered through the heavy shutter.
    drive = resample_poly(servo, 11, 10, axis=0)[:, ::-1] * 0.295
    drive *= np.minimum(1, np.arange(len(drive))[:, None] / 380.0)
    drive = drive[: len(body) - 258 * 2000]
    body[258 * 2000 :] += drive
    clack = sosfilt(
        butter(2, 680, fs=48000, output="sos"),
        resample_poly(servo[:5300], 7, 4, axis=0),
        axis=0,
    )
    clack *= (
        0.55
        * np.minimum(1, np.arange(len(clack))[:, None] / 85)
        * np.exp(-np.arange(len(clack))[:, None] / 1950)
    )
    body[311 * 2000 : 311 * 2000 + len(clack)] += clack
    assert abs(body).max() < 32767
    print("peak", abs(body).max())
    (here / "Sound").mkdir(exist_ok=True)
    wavfile.write(here / "Sound/Return.wav", 48000, body.astype(np.int16))


def finish():
    bed = wavfile.read(cinder / "Alley.wav")[1]
    lead = bed[: 156 * 2000]
    sound = wavfile.read(here / "Sound/Return.wav")[1]
    assert np.array_equal(bed[len(lead) : len(lead) + 90 * 2000], sound[: 90 * 2000])
    keys = [("DeliveryAir", j) for j in range(288, 444)]
    rv.write(
        "Homeward",
        keys + [("SupperReturn", j) for j in range(360)],
        np.concatenate((lead, sound)),
    )
    sp.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-i",
            rv.out.parent / "Cinder/Alley.mp4",
            "-i",
            out / "Homeward.mp4",
            "-filter_complex",
            "[0:v]tpad=stop_mode=clone:stop_duration=5.5,drawbox=x=0:y=0:w=iw:h=ih:color=black@0.6:t=fill:enable='gte(t,16)',drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf:text='CINDER    /    END OF ORIGINAL PREVIEW':fontsize=20:fontcolor=white:x=(w-tw)/2:y=(h-th)/2:enable='gte(t,16)'[top];[top][1:v]vstack=shortest=1[v]",
            "-map",
            "[v]",
            "-map",
            "1:a:0",
            "-c:a",
            "copy",
            "-c:v",
            "libx264",
            "-threads",
            "6",
            "-crf",
            "14",
            "-preset",
            "fast",
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
            out / "Door.mp4",
        ],
        check=True,
    )


if __name__ == "__main__":
    if "sound" in sys.argv:
        mix()
    if "finish" in sys.argv:
        finish()
    if "sheet" in sys.argv:
        rv.sheet(
            "trial",
            [
                ("SupperReturn", i)
                for i in (
                    81,
                    97,
                    112,
                    116,
                    124,
                    130,
                    139,
                    147,
                    177,
                    195,
                    215,
                    230,
                    249,
                    257,
                    276,
                    288,
                    298,
                    306,
                    314,
                    328,
                    356,
                )
            ],
            3,
            342,
        )
