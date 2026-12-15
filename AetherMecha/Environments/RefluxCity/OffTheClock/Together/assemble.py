"""Native 24 fps conform. Original audio timeline, two approved inserts, one encode."""

import sys, time, subprocess as sp
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from functools import partial

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent / "Sill"))
import edit as e
from source import master

sys.path.insert(0, str(here.parent / "Tact"))
from socket_mix import seat
import numpy as np
from scipy.io import wavfile

r = e.r
r.cv2.setNumThreads(1)
r.raw = root = e.root.parent / "Together"
out = e.out.parent / "Together"
out.mkdir(exist_ok=True, parents=True)
title = "Off_the_Clock_Review.mp4"
# Keep the 384-frame Homeward intact, let the same walk continue into the dinner cut.
reels = [
    ("WorkshopFull", range(888)),
    ("DeliveryFull", range(444)),
    ("SupperCarry", e.take[:201]),
    ("SupperCeiling", range(289, 328)),
    ("SupperDinner", range(240, 984)),
]
assert sum(len(f) for job, f in reels) == 2316
assert list(e.take[201:]) == list(range(289, 316))


def sound():
    bed = master()
    pcm = seat(bed)
    # Reconstruct the approved 16 seconds from Cinder + Threshold/Sill PCM.
    pre = bed[1176 * 2000 : 1332 * 2000].astype(np.int32)
    wind = wavfile.read(here.parent / "Aside/Sound/AlleyIn.wav")[1]
    assert len(wind) == len(pre) - 76000
    pre[76000:] += wind
    assert np.max(abs(pre)) < 32768
    ret = wavfile.read(here.parent / "Sill/Sound/Return.wav")[1]
    piece = np.concatenate((pre.astype(np.int16), ret))
    ref = e.root / "Homeward.wav"
    if ref.exists():
        assert np.array_equal(piece, wavfile.read(ref)[1])
    pcm[1176 * 2000 : 1560 * 2000] = piece
    assert np.array_equal(pcm[1560 * 2000 :], bed[1560 * 2000 :])
    assert pcm.shape == (2316 * 2000, 2)
    wavfile.write(root / "Review.wav", 48000, pcm)


def ready(job, n):
    marker = root / (job + ".started")
    file = root / job / f"{n:06}.exr"
    return (
        marker.exists()
        and file.exists()
        and file.stat().st_mtime > marker.stat().st_mtime
    )


def render():
    sound()
    stage = root / ("." + title)
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        "1920x1080",
        "-framerate",
        "24",
        "-i",
        "pipe:0",
        "-i",
        root / "Review.wav",
        "-vf",
        "scale=out_color_matrix=bt709",
        "-pix_fmt",
        "yuv420p",
        "-c:v",
        "libx264",
        "-crf",
        "14",
        "-preset",
        "fast",
        "-threads",
        "7",
        "-colorspace",
        "bt709",
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-c:a",
        "aac",
        "-b:a",
        "320k",
        "-movflags",
        "+faststart",
        stage,
    ]
    count = 0
    with sp.Popen(cmd, stdin=sp.PIPE) as encoder, ThreadPoolExecutor(10) as pool:
        for job, frames in reels:
            r.correction = (
                e.pickup_light
                if job in ("SupperCarry", "SupperCeiling")
                else e.base_print
            )
            print(time.ctime(), job, count, flush=True)
            for base in range(0, len(frames), 24):
                keys = [(job, int(i)) for i in frames[base : base + 24]]
                # Keep a three-frame margin behind MRQ. Wait for the final flush at reel ends.
                last = keys[-1][1]
                log = root / (job + ".log")
                until = time.time() + 480
                while not (
                    ready(job, last)
                    and (
                        ready(job, last + 3)
                        or "Movie Pipeline completed" in log.read_text(errors="ignore")
                    )
                ):
                    if time.time() > until:
                        raise TimeoutError((job, last))
                    time.sleep(1)
                for rgb in pool.map(partial(r.develop, finish=True), keys):
                    assert rgb.shape == (1080, 1920, 3) and rgb.dtype == np.uint8
                    encoder.stdin.write(rgb.tobytes())
                    count += 1
                if base % 120 == 0:
                    print(time.ctime(), count, flush=True)
        encoder.stdin.close()
        assert encoder.wait() == 0 and count == 2316
    stage.replace(out / title)


if __name__ == "__main__":
    render()
