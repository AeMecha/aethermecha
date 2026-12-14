"""Inspect linear MRQ dailies using the same display transform as Contacts."""

import sys, subprocess as sp, os, json
from pathlib import Path

os.environ["OPENBLAS_NUM_THREADS"] = "1"
from blocking import shots, parts
from audio import scratch as raw, root

sys.path.insert(0, str(root.parents[1] / "NightTransit/Panorama/Authoring/Hush"))
from motion import texture
from grade import read, print_frame, np, cv2
from PIL import Image, ImageDraw
from concurrent.futures import ThreadPoolExecutor
from scipy.signal import correlate
from scipy.io import wavfile

out = root.parents[3] / "Renders/RefluxCity/OffTheClock/PerformanceV2"
out.mkdir(exist_ok=True, parents=True)


from functools import partial
from balance import correction


def develop(args, finish=False):
    job, i = args
    a, h = read(raw / job / f"{i:06}.exr")
    assert np.isfinite(a).all() and int(h["unreal/sequenceFrameNumber"]) == i
    if finish or job.endswith("Review"):
        a = correction(a, next(p for p in parts if job.startswith(p)), i)
    return texture(print_frame(a, 0.85, a.shape[1] / 1920), i)


def sheet(job, mid=None):
    part = job.replace("Test", "").replace("Review", "")
    cuts = [round(s[0] * 24) for s in shots[part]] + [parts.get(part, 4)]
    frames = (
        [(s + e) // 2 for s, e in zip(cuts, cuts[1:])]
        if mid is None
        else [round(x * 24) for x in mid]
    )
    frames = [i for i in frames if (raw / job / f"{i:06}.exr").exists()]
    if not frames:
        return
    w = 336
    h = w * 9 // 16
    cols = 3
    plate = Image.new("RGB", (w * cols, h * ((len(frames) + cols - 1) // cols)))
    draw = ImageDraw.Draw(plate)
    for j, i in enumerate(frames):
        x = j % cols * w
        y = j // cols * h
        plate.paste(Image.fromarray(develop((job, i))).resize((w, h)), (x, y))
        draw.text(
            (x + 6, y + 4),
            f"{i} / {i / 24:.2f}",
            fill="white",
            stroke_width=1,
            stroke_fill="black",
        )
    plate.save(raw / (job + ".jpg"), quality=94)


def encode(part, finish=False):
    folder = raw if finish else out
    dest = folder / ("." + part + ".tmp.mp4")
    count = parts[part]
    job = part + "Review"
    cmd = [
        "ffmpeg",
        "-loglevel",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        "1280x720",
        "-framerate",
        "24",
        "-i",
        "pipe:0",
        "-i",
        str(raw / (part + ".wav")),
        "-c:v",
        "libx264",
        "-preset",
        "fast",
        "-crf",
        "15",
        "-pix_fmt",
        "yuv420p",
        "-color_primaries",
        "bt709",
        "-colorspace",
        "bt709",
        "-color_trc",
        "bt709",
        "-vf",
        "scale=out_color_matrix=bt709",
        "-c:a",
        "aac",
        "-b:a",
        "256k",
        "-threads",
        "7",
        "-movflags",
        "+faststart",
        str(dest),
    ]
    with sp.Popen(cmd, stdin=sp.PIPE) as enc, ThreadPoolExecutor(8) as pool:
        for start in range(0, count, 36):
            for rgb in pool.map(
                partial(develop, finish=finish),
                [(job, i) for i in range(start, min(start + 36, count))],
            ):
                assert rgb.shape == (720, 1280, 3)
                enc.stdin.write(rgb.tobytes())
        enc.stdin.close()
        assert enc.wait() == 0
    src = wavfile.read(raw / (part + ".wav"))[1].astype("f") / 32768
    x = np.frombuffer(
        sp.check_output(
            ["ffmpeg", "-loglevel", "error", "-i", str(dest), "-vn", "-f", "f32le", "-"]
        ),
        np.float32,
    ).reshape(-1, 2)
    off = int(np.argmax(correlate(x[:, 0], src[:, 0], method="fft")) - (len(src) - 1))
    coeff = float(np.corrcoef(src.ravel(), x[: len(src)].ravel())[0, 1])
    assert abs(off) < 12 and coeff > 0.96
    dest.replace(folder / (part + ".mp4"))
    print(part, "AAC lag and correlation", off, coeff, flush=True)
    if not finish:
        sheet(job)


if __name__ == "__main__":
    for name in sys.argv[1:]:
        if name in parts:
            encode(name)
        else:
            sheet(name)
