"""Test temporal alignment to the approved standalone edits without assuming identical noise."""

from pathlib import Path
import cv2, numpy as np
import json, subprocess

out = Path(__file__).resolve().parents[4] / "Renders/RefluxCity/OffTheClock"


def sample(movie, start, count):
    cap = cv2.VideoCapture(str(movie))
    assert cap.get(cv2.CAP_PROP_FPS) == 24
    cap.set(cv2.CAP_PROP_POS_FRAMES, start)
    result = []
    for i in range(count):
        ok, frame = cap.read()
        assert ok
        result.append(cv2.resize(frame, (160, 90), interpolation=cv2.INTER_AREA))
    cap.release()
    return np.array(result, dtype=np.int16)


for start, count, name in [
    (216, 288, "Tact/Work.mp4"),
    (1176, 384, "Sill/Homeward.mp4"),
]:
    x = sample(out / "Together/Off_the_Clock_Review.mp4", start, count)
    y = sample(out / name, 0, count)

    def changes(a):
        return abs(np.diff(a, axis=0)).mean((1, 2, 3))

    def cuts(a):
        return np.where(changes(a) > 9)[0] + 1

    diffs = abs(x - y).mean((1, 2, 3))
    print(name, "start", start, "duration frames", count)
    print(
        "Mean absolute difference after area downsampling",
        round(diffs.mean(), 3),
        "peak",
        round(diffs.max(), 3),
        "at",
        diffs.argmax(),
    )
    print("Standalone changes over 9/255", cuts(y))
    print("Full edit changes over 9/255", cuts(x))
    print(
        "Frame change correlation", round(np.corrcoef(changes(x), changes(y))[0, 1], 6)
    )
    assert np.corrcoef(changes(x), changes(y))[0, 1] > 0.98
    for k in (
        (22, 23, 46, 65, 79, 97, 252, 253)
        if start == 216
        else (301, 302, 316, 342, 365, 383)
    ):
        print(
            "Frame",
            k,
            "film",
            k + start,
            "mean absolute difference",
            round(diffs[k], 3),
        )


packets = json.loads(
    subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "v:0",
            "-show_entries",
            "packet=pts,duration:stream=time_base",
            "-of",
            "json",
            out / "Together/Off_the_Clock_Review.mp4",
        ]
    )
)
from fractions import Fraction

duration = 1 / (24 * Fraction(packets["streams"][0]["time_base"]))
pairs = sorted((int(pkt["pts"]), int(pkt["duration"])) for pkt in packets["packets"])
assert len(pairs) == 2316 and all(
    start == i * duration and length == duration
    for i, (start, length) in enumerate(pairs)
)
print("All 2316 video presentation timestamps are exactly one frame apart at 24 fps.")
