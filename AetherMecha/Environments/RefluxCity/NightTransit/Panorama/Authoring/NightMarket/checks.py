"""Recheck provenance, render metadata, and the unchanged background at delivery."""

import hashlib
import json

import cv2
import numpy as np
import OpenEXR
from PIL import Image

from finish import HERE, OUT, comp

prior = OUT.parent / "Undercurrent"
sources = HERE / "Sources"
for name, info in json.loads((sources / "Sources.json").read_text()).items():
    blob = (sources / name).read_bytes()
    assert hashlib.sha256(blob).hexdigest() == info["sha256"]
    assert hashlib.md5(blob, usedforsecurity=False).hexdigest() == info["md5"]
for name in ("Wide.png", "Linear/Wide.exr", "Linear/Wide_Z.exr"):
    print(name, hashlib.sha256((OUT / name).read_bytes()).hexdigest())
raw = comp.RAW / "Wide/000408.exr"
if raw.exists():
    assert raw.read_bytes() == (OUT / "Linear/Wide.exr").read_bytes()
headers = [
    OpenEXR.File(str(p / "Linear/Wide.exr"), header_only=True).header()
    for p in (prior, OUT)
]
match = [
    k
    for k in headers[0]
    if k.startswith(
        (
            "unreal/camera/cur",
            "unreal/camera/PathTracer/",
            "unreal/aa/",
            "unreal/sequenceFrameNumber",
        )
    )
]
assert len(match) >= 20
for k in match:
    assert headers[0][k] == headers[1][k], k
print("Matching camera and sampling fields", len(match))
for root in [prior, OUT]:
    frame = Image.open(root / "Wide.png")
    assert frame.size == (3840, 2160)
    print(root.name)
    # Count small separated bright regions, with the same threshold and areas in each gate.
    for name, box in [
        ("west", (0, 421, 910, 1350)),
        ("crossing", (837, 965, 1972, 1570)),
        ("east", (2730, 0, 3840, 1080)),
        ("drop", (1480, 1630, 2500, 2160)),
    ]:
        l = np.array(frame.crop(box).convert("L"))
        _, _, stats, _ = cv2.connectedComponentsWithStats((l > 92).astype(np.uint8), 8)
        area = stats[1:, -1]
        print(
            name,
            "bright islands",
            np.sum((area >= 8) & (area <= 420)),
            "mid",
            np.median(l),
            "p98",
            np.percentile(l, 98),
        )
