"""Night Transit • frame-exact, scene-linear finishing and assembly, no audio processing."""

import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_THREAD_LIMIT"] = "5"
from trace import RAW, OUT, read, cam, depth, print_frame, optics, np, cv2
import subprocess as sp, json, time, sys, multiprocessing as mp

ORIGINAL = OUT.parents[2] / "TheRuby/SensualPrime/Jay_Night_Transit.mp4"
MOVIE = OUT / "Night_Transit_Warmth_Within_the_Abyss.mp4"
PRINT = RAW / "Print"
cv2.setNumThreads(1)
parts = {"Coaches": (0, 1176, 0), "Crossing": (0, 330, 1176), "City": (330, 504, 1176)}


# Separate frame-open shutters prevent pre-roll and cross-camera subframes.
SHUTTERS = {("Coaches", 0): "First", ("Crossing", 186): "Reverse"}


def frame(arg):
    job, f, offset = arg
    name = f"{f:06}.exr"
    p = RAW / SHUTTERS.get((job, f), job) / name
    col, h = read(p)
    assert (
        int(h["unreal/sequenceFrameNumber"]) == f
        and np.isfinite(col).all()
        and col.shape == (1080, 1920, 3)
    ), p
    assert [
        int(h["unreal/aa/" + a + "SampleCount"]) for a in ("spatial", "temporal")
    ] == [1, 5]
    delta = 0
    if job == "City":
        z, m = depth(RAW / "CityDepth" / name)
        assert (
            int(m["unreal/sequenceFrameNumber"]) == f
            and np.isfinite(z).all()
            and z.shape == col.shape[:2]
        )
        delta = float(abs(cam(m) - cam(h)).max())
        assert delta < 0.012
        # The native fade has already reduced the plate radiance. Return to
        # plate level before integrating air and fade the unified image once.
        a = np.interp(f, [487, 494, 500, 503], [1.0, 0.81, 0.19, 0.0])
        image = optics.finish(col / max(a, 0.01), z, cam(m))
        if a < 1:
            image = (image * a**0.62 + 0.5).astype("uint8")
    else:
        # Hold faces below the lamps. Protect emissive display detail.
        exp = 0.8 if job == "Coaches" else 1.0
        image = print_frame(col, exp)
    plate = PRINT / f"{offset + f:06}.png"
    tmp = plate.with_suffix(".part.png")
    assert cv2.imwrite(str(tmp), image[:, :, ::-1], [cv2.IMWRITE_PNG_COMPRESSION, 1])
    tmp.replace(plate)
    return [f, float(col.mean()), float(col.max()), float(image.mean()), delta]


def develop(job, first=None, end=None):
    start, stop, offset = parts[job]
    if first is not None:
        start = first
    if end is not None:
        stop = end
    PRINT.mkdir(parents=True, exist_ok=True)
    if job == "City" and not (RAW / "mist.so").exists():
        optics.volume(np.array([[1]], "f"), np.ones(12, "f"))
    t = time.monotonic()
    rows = []
    with mp.get_context("spawn").Pool(3 if job == "City" else 5) as pool:
        for r in pool.imap(
            frame, [(job, i, offset) for i in range(start, stop)], chunksize=2
        ):
            rows.append(r)
            if len(rows) % 50 == 0:
                print(job, len(rows), round(time.monotonic() - t, 1), flush=True)
    (RAW / f"{job}.{start}-{stop}.json").write_text(json.dumps(rows))
    print(job, len(rows), round(time.monotonic() - t, 1), "seconds", flush=True)


def audio_info(path):
    data = sp.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "a:0",
            "-show_packets",
            "-show_entries",
            "packet=pts,duration,data_hash",
            "-show_data_hash",
            "sha256",
            "-of",
            "json",
            str(path),
        ]
    )
    return json.loads(data)["packets"]


def mux():
    assert all((PRINT / f"{i:06}.png").exists() for i in range(1680))
    out = RAW / "PrintReview.mp4"
    sp.run(
        [
            "ffmpeg",
            "-hide_banner",
            "-v",
            "error",
            "-y",
            "-framerate",
            "24",
            "-start_number",
            "0",
            "-i",
            str(PRINT / "%06d.png"),
            "-i",
            str(ORIGINAL),
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-map_metadata",
            "-1",
            "-map_chapters",
            "-1",
            "-movie_timescale",
            "48000",
            "-vf",
            "scale=out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p",
            "-color_primaries",
            "bt709",
            "-colorspace",
            "bt709",
            "-color_trc",
            "iec61966-2-1",
            "-c:v",
            "libx264",
            "-preset",
            "slow",
            "-crf",
            "14",
            "-threads",
            "14",
            "-c:a",
            "copy",
            "-movflags",
            "+faststart",
            str(out),
        ],
        check=True,
    )
    packets = audio_info(out)
    assert packets == audio_info(ORIGINAL), "Audio changed"
    streams = json.loads(
        sp.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(out)]
        )
    )["streams"]
    assert (
        len(streams) == 2
        and all(float(t["duration"]) == 70 for t in streams)
        and int(streams[0]["nb_frames"]) == 1680
    )
    sp.run(
        ["ffmpeg", "-v", "error", "-xerror", "-i", str(out), "-f", "null", "-"],
        check=True,
    )
    print("Audio timing and payload verified", len(packets), "packets", flush=True)
    out.replace(MOVIE)


if __name__ == "__main__":
    for op in sys.argv[1:]:
        if op == "mux":
            mux()
        else:
            job, *bounds = op.split(":")
            develop(job, *map(int, bounds))
