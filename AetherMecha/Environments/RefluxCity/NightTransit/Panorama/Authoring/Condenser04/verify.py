"""Inspect camera match, media playback and temporal variation in the actual MRQ frames."""

import re
import json
import subprocess
import numpy as np
import cv2
import OpenEXR
from pathlib import Path
from publish import RAW, OUT, DRIVE, F, CAM, project, load, finish

MEDIA = DRIVE / "UnrealProjects/AetherMecha/Content/Movies/VesperAir"


def header(job, f):
    with OpenEXR.File(str(RAW / job / f"{f:06}.exr"), header_only=True) as ex:
        return dict(ex.header())


def ad_quad(h):
    # Invert VESPER's existing UV fit and transform the four active corners into camera space.
    pts = []
    co, si = np.cos(np.deg2rad(-14)), np.sin(np.deg2rad(-14))
    for u, v in [(0, 0), (1, 0), (1, 1), (0, 1)]:
        uu = (u - 0.5) * 0.815 + 0.465
        vv = v * (0.815 * 26.1 / 28.3) + 0.018
        xx = -200 + (0.5 - uu) * 1740
        yy = -1257
        zz = 5970 + (0.5 - vv) * 2830
        pts.append([22100 + xx * co - yy * si, 7920 + xx * si + yy * co, -2080 + zz])
    return project(h, pts)


def portrait(a):
    y = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY).astype("f")
    low = cv2.GaussianBlur(y, (15, 15), 3.5)
    return (cv2.GaussianBlur(y, (5, 5), 1.0) - low)[25:86, 10:68]


def image(job, f):
    return cv2.imread(str(RAW / job / f"{f:06}.png"))


def sample(job, frames):
    points = []
    strip = []
    test = []
    last = None
    delta = []
    for f in frames:
        h = header(job, f)
        assert int(h["unreal/sequenceFrameNumber"]) == f
        pic = image(job, f)
        assert pic.shape == (1080, 1920, 3)
        mat = cv2.getPerspectiveTransform(ad_quad(h), F([[0, 0], [79, 0], [79, 119], [0, 119]]))
        ad = cv2.warpPerspective(pic, mat, (80, 120))
        points.append(portrait(ad))
        if f in (360, 385, 406, 408, 412, 415, 419, 440):
            strip.append(ad)
        if 408 <= f < 420:
            test.append(pic[480:620, 1020:1145].astype("f"))
        if last is not None:
            delta.append(np.mean(cv2.absdiff(pic, last)))
        last = pic
    refs = np.stack(
        [
            portrait(
                cv2.resize(
                    cv2.imread(str(MEDIA / f"Vesper_{k:04}.png")),
                    (80, 120),
                    interpolation=cv2.INTER_AREA,
                )
            )
            for k in range(64)
        ]
    )

    def variations(a):
        a = np.stack(a)
        b = a - a.mean(axis=0, keepdims=True)
        return b.ravel() / max(0.0001, np.linalg.norm(b))

    actual = variations(points)
    scores = [
        float(actual @ variations(refs[(np.array(frames) * 2 // 3 + offset) % 64]))
        for offset in range(-8, 9)
    ]
    cv2.imwrite(str(OUT / f"{job}_VESPER.png"), np.hstack(strip))
    assert min(delta) > 0
    return dict(
        first_frame=frames[0],
        last_frame=frames[-1],
        frames=len(frames),
        min_adjacent_rgb_change=float(min(delta)),
        max_adjacent_rgb_change=float(max(delta)),
        warehouse_rgb_mean_abs_delta_408_419=float(np.mean(abs(np.diff(np.stack(test), axis=0)))),
        vesper_portrait_motion_correlation=scores[8],
        peak_media_correlation=max(scores),
        peak_media_lag_in_source_frames=int(np.argmax(scores)) - 8,
    )


def stats(job):
    s = (RAW / (job + ".log")).read_text()
    assert (
        "LogMovieRenderPipeline: Error:" not in s
        and "Failed to compile Material for platform" not in s
    )
    h = header(job, 408)
    return dict(
        duration=re.search(r"Movie Pipeline completed. Duration: (\S+)", s)[1],
        peak_device_heap_mb=max(
            float(v) for v in re.findall(r"Total Allocated .*?Peak (\d+\.\d+) MB", s)
        ),
        spatial=int(h["unreal/aa/spatialSampleCount"]),
        temporal=int(h["unreal/aa/temporalSampleCount"]),
    )


def match():
    a, b = header("Before", 408), header("Wide", 408)
    keys = [
        k
        for k in a
        if k.startswith((CAM + "cur", CAM + "FinalImage/", CAM + "shutter", "unreal/aa/"))
        or k in ["unreal/sequenceFrameNumber", "unreal/frameRate"]
    ]
    diff = [k for k in keys if a[k] != b.get(k)]
    print("differences", diff)
    assert not diff
    assert len(keys) >= 12
    return {k: a[k] for k in keys}


def videos():
    info = {}
    for video, n in [
        ("Condenser_04.mp4", 84),
        ("Condenser_04_Ungraded.mp4", 84),
        ("Path_sample.mp4", 12),
    ]:
        cmd = [
            "ffprobe",
            "-v",
            "error",
            "-count_frames",
            "-show_entries",
            "stream=codec_name,width,height,nb_read_frames,r_frame_rate,duration,color_space,color_transfer",
            "-of",
            "json",
            str(OUT / video),
        ]
        streams = json.loads(subprocess.check_output(cmd))["streams"]
        assert int(streams[0]["nb_read_frames"]) == n and streams[0]["r_frame_rate"] == "24/1"
        if n == 84:
            assert len(streams) == 2 and abs(float(streams[1]["duration"]) - 3.5) < 0.04

            def pcm(inputs):
                data = subprocess.check_output(
                    [
                        "ffmpeg",
                        "-v",
                        "error",
                        *inputs,
                        "-map",
                        "0:a:0",
                        "-ac",
                        "2",
                        "-ar",
                        "48000",
                        "-f",
                        "f32le",
                        "-",
                    ]
                )
                return np.frombuffer(data, dtype="<f4")[:336000]

            ref = pcm(
                [
                    "-ss",
                    "15",
                    "-t",
                    "3.5",
                    "-i",
                    str(Path(__file__).resolve().parents[2] / "Source/UpperLine.wav"),
                ]
            )
            out = pcm(["-i", str(OUT / video)])
            corr = float(np.corrcoef(ref, out)[0, 1])
            assert corr > 0.99
            streams[1]["zero_lag_audio_correlation"] = corr
            cap = cv2.VideoCapture(str(OUT / video))
            assert cap.set(cv2.CAP_PROP_POS_FRAMES, 48)
            valid, im = cap.read()
            cap.release()
            assert valid
            if "Ungraded" in video:
                frame = image("Preview", 408)
            else:
                a, h = load(OUT / "Linear/000408.exr")
                d, _ = load(OUT / "UE_Display/000408.exr")
                frame = finish(a, d, h)[:, :, ::-1]
            difference = float(im.mean() - frame.mean())
            assert abs(difference) < 3.0
            streams[0]["decoded_mean_rgb_drift_8bit"] = difference
        info[video] = streams
    return info


def verify():
    summary = {
        "same_camera_aa_and_shutter": match(),
        "jobs": {
            j: stats(j)
            for j in (
                "Before",
                "Wide",
                "WideLinear",
                "Elevation",
                "Drive",
                "Gallery",
                "Preview",
                "PreviewLinear",
                "Path",
            )
        },
    }
    for job, frames in [("Preview", range(360, 444)), ("Path", range(408, 420))]:
        summary[job] = sample(job, frames)
        print(job, summary[job])
    summary["video"] = videos()
    (OUT / "Validation.json").write_text(json.dumps(summary, indent=2) + "\n")


if __name__ == "__main__":
    verify()
