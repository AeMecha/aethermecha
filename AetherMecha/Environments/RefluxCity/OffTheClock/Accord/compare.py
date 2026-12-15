"""Cut A and B from common heads and tails. Preserve the complete PCM at 24 fps."""

from pathlib import Path
import sys, json, subprocess as sp
from concurrent.futures import ThreadPoolExecutor
from functools import partial
from scipy.io import wavfile
import numpy as np

home = Path(__file__).resolve().parent
sys.path.insert(0, str(home.parent / "Meridian"))
import review as r

r.raw = r.raw.parent / "Accord"
out = r.out.parent / "Accord"
out.mkdir(exist_ok=True, parents=True)


def segment(name, a, b, job):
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
        "6",
        "-color_primaries",
        "bt709",
        "-colorspace",
        "bt709",
        "-color_trc",
        "bt709",
        r.raw / (name + ".mp4"),
    ]
    with sp.Popen(cmd, stdin=sp.PIPE) as enc, ThreadPoolExecutor(6) as pool:
        for start in range(a, b, 18):
            for i, img in enumerate(
                pool.map(
                    partial(r.develop, finish=True),
                    [("Workshop" + job, k) for k in range(start, min(start + 18, b))],
                ),
                start,
            ):
                assert img.shape == (1080, 1920, 3)
                if name == "ryder" and i == 545:
                    r.Image.fromarray(img).save(out / "Ryder.png")
                enc.stdin.write(img.tobytes())
    assert enc.returncode == 0
    print(name, b - a, flush=True)


def edit():
    from source import master

    sr, work = 48000, master()
    sample = work[384 * 2000 : 600 * 2000]
    wavfile.write(r.raw / "Both.wav", sr, np.concatenate([sample, sample]))
    playlist = r.raw / "cuts.ffconcat"
    playlist.write_text(
        "ffconcat version 1.0\n"
        + "".join(
            f"file '{k}.mp4'\nduration {n / 24}\n"
            for k, n in [
                ("head", 120),
                ("rig", 57),
                ("tail", 39),
                ("head", 120),
                ("ryder", 57),
                ("tail", 39),
            ]
        )
    )
    sp.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            playlist,
            "-i",
            out.parent / "Aside/Reply.mp4",
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-c:v",
            "copy",
            "-c:a",
            "copy",
            "-movflags",
            "+faststart",
            out / "Reply.mp4",
        ],
        check=True,
    )


if __name__ == "__main__":
    from shutil import copyfile

    for a, b in [("head", "head"), ("tail", "tail"), ("ryder", "rig")]:
        copyfile(r.raw.parent / "Aside" / (a + ".mp4"), r.raw / (b + ".mp4"))
    segment("ryder", 504, 561, "Reaction")
    edit()
