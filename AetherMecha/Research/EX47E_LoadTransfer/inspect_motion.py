"""Measure temporal coherence on the ungraded display frames and verify encoded deliverables."""

import json
import subprocess
import cv2
import numpy as np
from finish import out, linear, read, film, display, rgb8


def image(path):
    source, _ = read(path)
    view = cv2.resize(source, (960, 540), interpolation=cv2.INTER_AREA)
    return cv2.cvtColor(rgb8(display(film(view))), cv2.COLOR_RGB2GRAY)


def difference(previous, current, flow_estimator):
    # Backward dense registration accounts for the dolly and articulating machinery.
    flow = flow_estimator.calc(current, previous, None)
    warped = cv2.remap(previous, grid_x + flow[:, :, 0], grid_y + flow[:, :, 1], cv2.INTER_LINEAR)
    grad = cv2.magnitude(cv2.Sobel(current, cv2.CV_32F, 1, 0), cv2.Sobel(current, cv2.CV_32F, 0, 1))
    region = (
        (current > 12)
        & (current < 239)
        & (grad < 48)
        & (grid_x > 14)
        & (grid_x < 946)
        & (grid_y > 12)
        & (grid_y < 528)
    )
    delta = np.abs(current.astype(np.float32) - warped)
    return [float(v) for v in np.quantile(delta[region], [0.5, 0.95, 0.99])]


grid_x, grid_y = np.meshgrid(np.arange(960, dtype="f"), np.arange(540, dtype="f"))
flow = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
paths = sorted(linear.glob("*.exr"))
assert len(paths) == 132
diff = []
previous = image(paths[0])
for path in paths[1:]:
    current = image(path)
    diff.append(difference(previous, current, flow))
    previous = current
worst = int(np.argmax(np.array(diff)[:, 1]) + 1)
streams = {}
for file in ("EX47E_LoadTransfer.mp4", "EX47E_LoadTransfer_Ungraded.mp4", "Lumen_blocking.mp4"):
    report = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-count_frames",
            "-show_entries",
            "stream=codec_name,nb_read_frames,avg_frame_rate,width,height,color_transfer,duration,pix_fmt",
            "-of",
            "json",
            str(out / file),
        ]
    )
    stream = json.loads(report)["streams"][0]
    assert (
        stream["avg_frame_rate"] == "24/1"
        and stream["nb_read_frames"] == "132"
        and float(stream["duration"]) == 5.5
    )
    assert (int(stream["width"]), int(stream["height"])) == (
        (960, 540) if file.startswith("Lumen") else (1920, 1080)
    )
    streams[file] = stream
result = {
    "registered_residual_8bit": {
        "domain": "960x540 ungraded display view, shaded low-gradient pixels, moving occlusion edges excluded by gradient only",
        "median_of_pairwise_95th_percentiles": float(np.median(np.array(diff)[:, 1])),
        "max_pairwise_95th_percentile": diff[worst - 1][1],
        "worst_adjacent_pair": [worst - 1, worst],
        "per_pair_median_95th_99th": diff,
    },
    "decoded_streams": streams,
}
(out / "Validation.json").write_text(json.dumps(result, indent=2))
print(
    "Temporal residual median / maximum, 95th per pair",
    np.median(np.array(diff)[:, 1]),
    diff[worst - 1][1],
    worst,
)
