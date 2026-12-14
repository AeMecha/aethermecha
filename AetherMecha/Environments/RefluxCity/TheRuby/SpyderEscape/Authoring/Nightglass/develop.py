"""Print Lock Nine from MRQ negatives and preserve the signed-off mix.

Use 'plates --follow' during rendering, or 'plates' after rendering.
Use 'deliver' for a checked, atomic publish, and 'restore' to reprint archived EXRs.
"""

from pathlib import Path
import argparse, hashlib, json, multiprocessing as mp, os, subprocess as sp
import sys, tarfile, time, shutil

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_THREAD_LIMIT"] = "5"
HERE = Path(__file__).resolve().parent
AUTHOR = HERE.parents[3] / "NightTransit/Panorama/Authoring"
sys.path[:0] = [str(AUTHOR / x) for x in ("Warmth", "Hush")]
from grade import read, print_frame, np, cv2, RAW, OUT
from motion import texture
from print_cut import audio_info
from review import frames, stamp

cv2.setNumThreads(1)
BASE = RAW.parent / "LockNight"
SRC = BASE / "Exchange"
PRINT = BASE / "Print"
OUT = OUT.parents[2] / "TheRuby/SensualPrime/Nightglass"
LIB = OUT / "Linear"
PREVIOUS = OUT.parent / "Lock_Nine.mp4"
MOVIE = OUT / "Lock_Nine_Nightglass.mp4"
N = 1705
GROUP = 72


def batches():
    for start in range(0, N, GROUP):
        end = min(start + GROUP, N)
        yield range(start, end), LIB / f"Exchange_{start:04}-{end - 1:04}.tar"


def source(i):
    return SRC / f"{i:06}.exr"


def make(i):
    image, h = read(source(i))
    assert image.shape == (1080, 1920, 3) and np.isfinite(image).all(), i
    assert (
        h["unreal/sequenceName"] == "LS_LockNine"
        and int(h["unreal/sequenceFrameNumber"]) == i
    ), i
    assert [
        int(h["unreal/aa/" + k + "SampleCount"]) for k in ("spatial", "temporal")
    ] == [1, 5]
    pic = texture(print_frame(image, 0.80), i)
    if not i:
        # The standalone film opens with one frame of black.
        pic[:] = 0
    dest = PRINT / f"{i:06}.png"
    tmp = dest.with_suffix(".part.png")
    assert cv2.imwrite(str(tmp), pic[:, :, ::-1], [cv2.IMWRITE_PNG_COMPRESSION, 1])
    tmp.replace(dest)
    return [
        i,
        h["unreal/shotName"],
        h["unreal/cameraName"],
        round(float(pic.mean()), 4),
        round(float(image.max()), 4),
    ]


def restore():
    # Restore only the enumerated files into an empty render directory.
    if SRC.exists() and any(SRC.iterdir()):
        raise RuntimeError("Move the existing scratch Exchange folder before restoring")
    SRC.mkdir(parents=True, exist_ok=True)
    (BASE / "Exchange.started").touch()
    for span, archive in batches():
        with tarfile.open(archive) as tar:
            for i in span:
                p = source(i)
                member = tar.getmember("Exchange/" + p.name)
                assert member.isfile()
                with tar.extractfile(member) as data, p.open("xb") as dest:
                    shutil.copyfileobj(data, dest)


def plates(follow=False, archive=True, resume=False):
    marker = BASE / "Exchange.started"
    start = marker.stat().st_mtime_ns
    PRINT.mkdir(parents=True, exist_ok=True)
    LIB.mkdir(parents=True, exist_ok=True)
    log = []
    with mp.get_context("spawn").Pool(5) as pool:
        for span, reel in batches():
            ahead = source(min(N - 1, span.stop + 2))
            limit = time.monotonic() + 720
            while not ahead.exists() or ahead.stat().st_mtime_ns < start:
                if not follow or time.monotonic() > limit:
                    raise FileNotFoundError(ahead)
                time.sleep(3)
            if follow and span.stop == N:
                time.sleep(1)
            assert marker.stat().st_mtime_ns == start
            assert all(source(i).stat().st_mtime_ns >= start for i in span)
            progress = PRINT / (reel.stem + ".json")
            if (
                resume
                and progress.is_file()
                and (not archive or reel.is_file())
                and all(
                    (PRINT / f"{i:06}.png").is_file()
                    and (PRINT / f"{i:06}.png").stat().st_mtime_ns
                    >= source(i).stat().st_mtime_ns
                    for i in span
                )
                and progress.stat().st_mtime_ns >= Path(__file__).stat().st_mtime_ns
            ):
                saved = json.loads(progress.read_text())
                assert [x[0] for x in saved] == list(span)
                log += saved
                continue
            part = pool.map(make, span, chunksize=2)
            log += part
            if archive:
                temp = reel.with_suffix(".part")
                with tarfile.open(temp, "w") as dst:
                    for i in span:
                        dst.add(source(i), arcname="Exchange/" + source(i).name)
                with tarfile.open(temp) as tar:
                    assert tar.getnames() == [
                        "Exchange/" + source(i).name for i in span
                    ]
                temp.replace(reel)
            progress.write_text(json.dumps(part))
            print(f"Printed {span.stop} / {N} through {log[-1][2]}", flush=True)
    (BASE / "Developed.json").write_text(json.dumps(log, indent=1) + "\n")


def metadata(p):
    return json.loads(
        sp.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "stream=codec_type,time_base,nb_frames,start_time,duration,width,height,r_frame_rate:format_tags=title,comment",
                "-of",
                "json",
                str(p),
            ]
        )
    )


def deliver():
    rec = json.loads((BASE / "Developed.json").read_text())
    assert len(rec) == N and all(r[0] == i for i, r in enumerate(rec))
    marker = (BASE / "Exchange.started").stat().st_mtime_ns
    assert all((PRINT / f"{i:06}.png").stat().st_mtime_ns >= marker for i in range(N))
    out = BASE / "Review.mp4"
    sp.run(
        [
            "ffmpeg",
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
            str(PREVIOUS),
            "-map",
            "0:v",
            "-map",
            "1:a",
            "-map_metadata",
            "1",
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
            "-crf",
            "14",
            "-preset",
            "slow",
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
    meta = metadata(out)
    before = metadata(PREVIOUS)
    assert meta["format"] == before["format"]
    v, a = meta["streams"]
    assert a == before["streams"][1]
    assert (
        int(v["nb_frames"]),
        v["r_frame_rate"],
        v["width"],
        v["height"],
        v["duration"],
    ) == (N, "24/1", 1920, 1080, before["streams"][0]["duration"])
    mix = audio_info(PREVIOUS)
    assert mix == audio_info(out)
    times = json.loads(
        sp.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-select_streams",
                "v:0",
                "-show_entries",
                "packet=pts",
                "-of",
                "json",
                str(out),
            ]
        )
    )["packets"]
    num, den = map(int, v["time_base"].split("/"))
    assert sorted(int(d["pts"]) * num * 24 for d in times) == list(
        range(0, N * den, den)
    )
    changes = []
    dark = []
    diffs = []
    cuts = []
    last = None
    for i, img in enumerate(frames(out, 384)):
        pic = np.asarray(img, dtype="int16")
        if pic.mean() < 1:
            dark.append(i)
        if i == 0 or rec[i][1:3] != rec[i - 1][1:3]:
            cuts.append([i, stamp(i), rec[i][1], rec[i][2]])
        if last is not None:
            diff = float(np.abs(pic - last).mean())
            if diff == 0:
                changes.append(i)
            diffs.append([round(diff, 4), i])
        last = pic
    assert i + 1 == N
    report = dict(
        movie=MOVIE.name,
        frames=N,
        rate=v["r_frame_rate"],
        duration=v["duration"],
        audio_packets_verified=len(mix),
        audio_sha256=hashlib.sha256(
            json.dumps(mix, sort_keys=True).encode()
        ).hexdigest(),
        complete_decode=True,
        all_timecodes_verified=True,
        credits_preserved=True,
        very_dark=dark,
        identical_neighbors_at_384=changes,
        largest_deltas=sorted(diffs, reverse=True)[:25],
        camera_changes=cuts,
    )
    print(
        "Checked",
        N,
        "pictures,",
        len(mix),
        "AAC packets,",
        len(cuts),
        "camera runs. Very dark:",
        dark,
        "Identical adjacent:",
        changes,
    )
    (OUT / "Playback.json").write_text(json.dumps(report, indent=2) + "\n")
    out.replace(MOVIE)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("job", choices=("plates", "restore", "deliver"))
    parser.add_argument("--follow", action="store_true")
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--no-archive", action="store_true")
    opts = parser.parse_args()
    if opts.job == "plates":
        plates(opts.follow, not opts.no_archive, opts.resume)
    elif opts.job == "restore":
        restore()
    else:
        deliver()
