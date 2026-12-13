"""Check finished deliverables at all 132 frames and compare the matched native-resolution stills."""

import json
import subprocess
from pathlib import Path
import cv2
import numpy as np
from PIL import Image
from composite import out, read, Y

frames = out / "Frames"
base = out.parent / "EX47E_LoadTransfer"
a, b, c = [
    np.asarray(Image.open(frames / filename)).astype("f")
    for filename in ["094_A_previous.png", "094_B_relight.png", "094_C_composite.png"]
]
assert (frames / "094_A_previous.png").read_bytes() == (
    base / "Frames/094_Heel_finished.png"
).read_bytes()
_, meta = read(frames / "094_ServiceLight_linear.exr")
_, oldmeta = read(base / "Linear/000094.exr")
common = [
    k
    for k in meta
    if k in oldmeta
    and any(
        tag in k.lower()
        for tag in (
            "location",
            "rotation",
            "focallength",
            "shutter",
            "sensorwidth",
            "sensorheight",
            "samplecount",
        )
    )
]
mismatch = {k: [meta[k], oldmeta[k]] for k in common if meta[k] != oldmeta[k]}
assert not mismatch, mismatch


def regional(region):
    h, w = a.shape[:2]
    x0, y0, x1, y1 = region
    sl = np.s_[int(y0 * h) : int(y1 * h), int(x0 * w) : int(x1 * w)]
    return {
        pair: round(float(np.abs(left[sl] - right[sl]).mean()), 2)
        for pair, left, right in [("A_to_B", a, b), ("B_to_C", b, c), ("A_to_C", a, c)]
    }


areas = {
    name: regional(region)
    for name, region in dict(
        full=(0, 0, 1, 1),
        housing=(0.40, 0.10, 0.58, 0.60),
        manifold=(0.01, 0.45, 0.23, 0.75),
        ground=(0.14, 0.85, 0.78, 1),
    ).items()
}


def inspect_movie(filename):
    p = out / filename
    report = json.loads(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-count_frames",
                "-show_entries",
                "stream=avg_frame_rate,nb_read_frames,color_space,color_transfer,color_primaries,duration,width,height",
                "-of",
                "json",
                str(p),
            ]
        )
    )["streams"][0]
    assert (
        report["width"],
        report["height"],
        report["avg_frame_rate"],
        report["nb_read_frames"],
        float(report["duration"]),
    ) == (1280, 720, "24/1", "132", 5.5)
    return report


hh, ww = 360, 640
gy, gx = np.mgrid[:hh, :ww].astype("f")
flow = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)


def analyze(filename):
    cap = cv2.VideoCapture(str(out / filename))
    last = None
    res = []
    for i in range(132):
        ok, frame = cap.read()
        assert ok, (filename, i)
        y = cv2.cvtColor(
            cv2.resize(frame, (ww, hh), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY
        )
        if last is not None:
            uv = flow.calc(y, last, None)
            warp = cv2.remap(last, gx + uv[:, :, 0], gy + uv[:, :, 1], cv2.INTER_LINEAR)
            grad = cv2.magnitude(cv2.Sobel(y, cv2.CV_32F, 1, 0), cv2.Sobel(y, cv2.CV_32F, 0, 1))
            valid = (
                (grad < 42)
                & (y > 12)
                & (y < 238)
                & (gx > 8)
                & (gx < ww - 8)
                & (gy > 8)
                & (gy < hh - 8)
            )
            diff = abs(warp.astype("f") - y)
            res.append(float(np.quantile(diff[valid], 0.95)))
        last = y
    cap.release()
    return {
        "median_of_95th_percentiles": float(np.median(res)),
        "worst_95th": max(res),
        "worst_pair_ends_at": int(np.argmax(res)) + 1,
    }


streams = {}
for name in ("EX47E_PhotographicBay.mp4", "EX47E_ServiceLight_Ungraded.mp4"):
    streams[name] = {
        "stream": inspect_movie(name),
        "low_gradient_motion_compensated_residual_8bit": analyze(name),
    }
assert (
    len(list((out / "LinearPreview").glob("*.exr")))
    == len(list((out / "DepthPreview").glob("*.exr")))
    == 132
)
data = dict(
    streams=streams,
    matched_metadata={k: meta[k] for k in common},
    matched_still_mean_absolute_RGB_difference_0_to_255=areas,
)
(out / "Validation.json").write_text(json.dumps(data, indent=2))
print(json.dumps(data, indent=2))
