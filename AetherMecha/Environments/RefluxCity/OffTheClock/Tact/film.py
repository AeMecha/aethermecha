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

r.raw = r.raw.parent / "Tact"
out = r.out.parent / "Tact"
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
    from shutil import copyfile

    for i in [216, 217, *range(469, 504)]:
        name = f"{i:06}.exr"
        copyfile(r.raw / "WorkshopBefore" / name, r.raw / "WorkshopAfter" / name)
    segment("new", 216, 504, "After")
    from socket_mix import seat

    dry = master()
    excerpt = slice(216 * 2000, 504 * 2000)
    audio = seat(dry)[excerpt]
    every = np.concatenate((dry[excerpt], audio))
    wavfile.write(r.raw / "Work.wav", 48000, audio)
    wavfile.write(r.raw / "Both.wav", 48000, every)
    playlist = r.raw / "cuts.ffconcat"
    playlist.write_text(
        "ffconcat version 1.0\nfile 'old.mp4'\nduration 12\nfile 'new.mp4'\nduration 12\n"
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
            r.raw / "Both.wav",
            "-map",
            "0:v",
            "-map",
            "1:a",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "320k",
            "-movflags",
            "+faststart",
            out / "Ratchet.mp4",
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
            r.raw / "old.mp4",
            "-i",
            r.raw / "new.mp4",
            "-filter_complex",
            "[0:v][1:v]vstack,setpts=2*PTS,fps=24",
            "-an",
            "-pix_fmt",
            "yuv420p",
            "-c:v",
            "libx264",
            "-preset",
            "fast",
            "-threads",
            "8",
            "-crf",
            "16",
            "-movflags",
            "+faststart",
            out / "HalfSpeed.mp4",
        ],
        check=True,
    )


if __name__ == "__main__":
    segment("old", 216, 504, "Before")
    edit()
    sp.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-i",
            r.raw / "new.mp4",
            "-i",
            r.raw / "Work.wav",
            "-t",
            "12",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "320k",
            "-movflags",
            "+faststart",
            out / "Work.mp4",
        ],
        check=True,
    )
