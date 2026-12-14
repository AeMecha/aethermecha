"""Develop only the selected performance excerpt. Mix from the signed-off cut."""

import os, sys, json, subprocess as sp, multiprocessing as mp
from pathlib import Path

os.environ["OPENBLAS_NUM_THREADS"] = "1"
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "Warmth"))
from grade import RAW, OUT, read, print_frame, np, cv2

cv2.setNumThreads(1)
B = RAW.parent / "Cast"
E = OUT.parent / "Cast"
lo, hi = 716, 922


def process(f):
    c, h = read(B / "Lines" / f"{f:06}.exr")
    assert (
        c.shape == (900, 1600, 3)
        and np.isfinite(c).all()
        and int(h["unreal/sequenceFrameNumber"]) == f
    )
    assert [
        int(h["unreal/aa/" + s + "SampleCount"]) for s in ("spatial", "temporal")
    ] == [1, 5]
    a = print_frame(c, 0.8, c.shape[1] / 1920)
    assert cv2.imwrite(
        str(B / "Print" / f"{f:06}.png"),
        a[:, :, ::-1],
        [cv2.IMWRITE_PNG_COMPRESSION, 1],
    )
    return cv2.resize(a, (160, 90), interpolation=cv2.INTER_AREA)


def develop():
    E.mkdir(parents=True, exist_ok=True)
    (B / "Print").mkdir(exist_ok=True)
    with mp.get_context("spawn").Pool(5) as pool:
        contact = np.array(pool.map(process, range(lo, hi)), dtype="f")
    delta = np.abs(np.diff(contact, axis=0)).mean(axis=(1, 2, 3))
    assert delta.min() > 0
    review = {
        "rangeInclusive": [lo, hi - 1],
        "fps": 24,
        "dimensions": [1600, 900],
        "samples": [1, 5],
        "framesChecked": int(len(contact)),
        "minAbsDifference": float(delta.min()),
        "largestChanges": {
            int(i) + lo + 1: float(delta[i]) for i in np.argsort(-delta)[:8]
        },
    }
    print(review, flush=True)
    (HERE / "Performance.json").write_text(json.dumps(review, indent=2))


def mux():
    output = E / "Performance.mp4"
    run = [
        "ffmpeg",
        "-loglevel",
        "error",
        "-y",
        "-framerate",
        "24",
        "-start_number",
        str(lo),
        "-i",
        str(B / "Print/%06d.png"),
        "-ss",
        str(lo / 24),
        "-t",
        str((hi - lo) / 24),
        "-i",
        str(OUT / "Night_Transit_Warmth_Within_the_Abyss.mp4"),
        "-map",
        "0:v:0",
        "-map",
        "1:a:0",
        "-frames:v",
        str(hi - lo),
        "-vf",
        "scale=out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p",
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-colorspace",
        "bt709",
        "-c:v",
        "libx264",
        "-crf",
        "14",
        "-preset",
        "fast",
        "-c:a",
        "aac",
        "-b:a",
        "256k",
        "-movflags",
        "+faststart",
        str(output),
    ]
    sp.run(run, check=True)
    sp.run(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-xerror",
            "-i",
            str(output),
            "-f",
            "null",
            "-",
        ],
        check=True,
    )
    sp.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "stream=codec_name,nb_frames,r_frame_rate,duration,start_time",
            str(output),
        ],
        check=True,
    )


if __name__ == "__main__":
    if "--mux-only" not in sys.argv:
        develop()
    mux()
