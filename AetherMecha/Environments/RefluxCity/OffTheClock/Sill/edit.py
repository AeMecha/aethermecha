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
r.raw = root = cinder.parent / "Sill"
rv.out = out = rv.out.parent / "Sill"
for d, label in [
    (root / "Return", "SupperReturn"),
    (root / "Ceiling", "SupperCeiling"),
    (root / "Profile", "SupperSight"),
    (cinder / "DeliveryAir", "DeliveryAir"),
    (cinder / "SupperAir", "SupperAir"),
    (root.parent / "Meridian/SupperReview", "SupperReview"),
]:
    k = root / label
    if not k.exists() and not k.is_symlink():
        k.symlink_to(d, target_is_directory=True)


# White-balance the spill on the face within the close-up only. Keep a soft
# shoulder on the highlights crossing the doorway. All values scene linear.
base_print = r.correction


def pickup_light(rgb, part, i):
    if part != "Supper":
        return base_print(rgb, part, i)
    a = base_print(rgb, part, 210 if 207 <= i < 283 else i)
    h, w = a.shape[:2]
    y, x = np.ogrid[:h, :w]
    x = x.astype(np.float32) / w
    y = y.astype(np.float32) / h
    if 25 <= i < 75:
        cr, cg, cb = r.cv2.split(a)
        oval = np.exp(-((((x - 0.478) / 0.163) ** 2 + ((y - 0.355) / 0.359) ** 2) ** 2))
        skin = np.clip((cr - cb) / (0.026 + cr) * 2.35, 0, 1) * np.clip(
            (cr - 0.018) / 0.12, 0, 1
        )
        # Preserve the deep red in the transparent lenses and the jacket tape.
        skin *= np.clip((cg / (cr + 0.001) - 0.11) * 8, 0, 1)
        key = r.cv2.GaussianBlur(skin, (7, 7), 1.45) * oval
        return a * (1 + key[..., None] * np.array([-0.202, 0.095, 0.32], np.float32))
    if i >= 207:
        l = np.einsum("ijk,k->ij", a, np.array([0.2126, 0.7152, 0.0722], np.float32))
        zone = np.exp(
            -(
                (
                    ((x - (0.52 if i < 283 else 0.84)) / 0.30) ** 2
                    + ((y - 0.29) / 0.31) ** 2
                )
                ** 2
            )
        )
        bright = np.maximum(l - 0.23, 0)
        return a * (1 - 0.85 * zone * bright / (bright + 0.31))[..., None]
    return a


r.correction = pickup_light


def mix():
    t = np.arange(228 * 2000) / 2000

    def env(*pairs):
        x, y = np.array(pairs).T
        return PchipInterpolator(x, y)(t.clip(x[0], x[-1]))[:, None]

    src = here.parent / "Meridian/Sound"

    def read(name):
        sr, a = wavfile.read(src / (name + ".wav"))
        assert sr == 48000
        return a.astype(float)

    body = master()[1332 * 2000 :][: len(t)].astype(float)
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
        (172, 0.62),
        (186, 0.45),
        (200, 0.15),
        (219, 0),
    )
    gain = env(
        (0, 1.88),
        (23, 1.42),
        (139, 1.47),
        (162, 1.19),
        (185, 0.8),
        (198, 0.54),
        (217, 0.11),
        (227, 0.03),
    )
    air = np.rint((portion(through) + portion(air - through) * hf) * gain * 32768)
    room = env((90, 0), (130, 1))
    old = wavfile.read(here.parent / "Aside/Sound/AlleyOut.wav")[1]
    air[: len(old)] += np.rint((1 - room[: len(old)]) * (old - air[: len(old)]))
    body += air
    servo = read("Servo")
    # Reuse the drive with a lower pitch on descent. The last latch comes
    # from the initial solenoid noise, filtered through the heavy shutter.
    drive = resample_poly(servo, 11, 10, axis=0)[:, ::-1] * 0.244
    drive *= np.minimum(1, np.arange(len(drive))[:, None] / 380.0)
    drive = drive[: len(body) - 186 * 2000]
    body[186 * 2000 :] += (
        drive * env((186, 1), (197, 0.82), (218, 0.41), (227, 0))[186 * 2000 :]
    )
    clack = sosfilt(
        butter(2, 680, fs=48000, output="sos"),
        resample_poly(servo[:5300], 7, 4, axis=0),
        axis=0,
    )
    clack *= (
        0.35
        * np.minimum(1, np.arange(len(clack))[:, None] / 85)
        * np.exp(-np.arange(len(clack))[:, None] / 1950)
    )
    body[220 * 2000 : 220 * 2000 + len(clack)] += clack
    assert abs(body).max() < 32767
    print("peak", abs(body).max())
    (here / "Sound").mkdir(exist_ok=True)
    wavfile.write(here / "Sound/Return.wav", 48000, body.astype(np.int16))


# Linear-time edits between walking beats. No picture retiming or audio splicing.
take = np.r_[0:146, 171:188, 234:272, 289:316]
assert len(take) == 228 and take[186] == 257


def finish():
    bed = wavfile.read(cinder / "Alley.wav")[1]
    lead = bed[: 156 * 2000]
    sound = wavfile.read(here / "Sound/Return.wav")[1]
    assert np.array_equal(bed[len(lead) : len(lead) + 90 * 2000], sound[: 90 * 2000])
    keys = [("DeliveryAir", j) for j in range(288, 444)]
    rv.write(
        "Homeward",
        keys + [("SupperCeiling" if j >= 283 else "SupperReturn", j) for j in take],
        np.concatenate((lead, sound)),
    )
    # Show the matching Threshold take above the revised pass.
    sp.run(
        [
            "ffmpeg",
            "-y",
            "-v",
            "error",
            "-i",
            out.parent / "Threshold/Homeward.mp4",
            "-i",
            out / "Homeward.mp4",
            "-filter_complex",
            "[0:v][1:v]vstack=shortest=1[v]",
            "-map",
            "[v]",
            "-map",
            "1:a:0",
            "-t",
            "16",
            "-c:a",
            "copy",
            "-pix_fmt",
            "yuv420p",
            "-c:v",
            "libx264",
            "-crf",
            "14",
            "-preset",
            "fast",
            "-threads",
            "6",
            "-movflags",
            "+faststart",
            out / "Door.mp4",
        ],
        check=True,
    )
    sp.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-i",
            out / "Homeward.mp4",
            "-vf",
            "setpts=2*PTS,fps=24",
            "-an",
            "-c:v",
            "libx264",
            "-threads",
            "6",
            "-crf",
            "14",
            "-preset",
            "fast",
            "-movflags",
            "+faststart",
            out / "HalfSpeed.mp4",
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
                ("SupperCeiling" if 283 <= i < 328 else "SupperReturn", i)
                for i in (
                    40,
                    52,
                    66,
                    81,
                    97,
                    116,
                    124,
                    134,
                    139,
                    147,
                    150,
                    177,
                    183,
                    191,
                    199,
                    211,
                    225,
                    241,
                    246,
                    252,
                    257,
                    263,
                    268,
                    275,
                    283,
                    289,
                    296,
                    301,
                    308,
                    315,
                    325,
                    330,
                    338,
                )
            ],
            4,
            294,
        )
