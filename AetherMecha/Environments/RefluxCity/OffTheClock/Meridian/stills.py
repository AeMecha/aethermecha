"""Matched linear frames from each part with the final print balance."""

from review import *
from blocking import hero
from shutil import copyfile
from grade import Y
import json

board = Image.new("RGB", (1360, 1260), (8, 13, 22))
pen = ImageDraw.Draw(board)
meta = {}
for j, (part, i) in enumerate(hero.items()):
    for k, method in enumerate(("Review", "Path")):
        job = part + method
        f = raw / job / f"{i:06}.exr"
        a, h = read(f)
        assert int(h["unreal/sequenceFrameNumber"]) == i and np.isfinite(a).all()
        if k:
            assert a.shape == (1080, 1920, 3)
            assert "unreal/camera/PathTracer/focalLength" in h
        else:
            assert a.shape == (720, 1280, 3)
        samples = [
            int(h["unreal/aa/" + s + "SampleCount"]) for s in ("spatial", "temporal")
        ]
        assert samples == ([2, 26] if k else [1, 3])
        target = out / "Linear"
        target.mkdir(exist_ok=True)
        copyfile(f, target / (job + ".exr"))
        rgb = Image.fromarray(develop((job, i), finish=True))
        if k:
            rgb.save(out / (part + ".png"))
        x, y = 18 + k * 670, 12 + j * 415
        pen.text(
            (x, y),
            f"{part.upper()}    /    {i:03d}    /    "
            + ("PATH TRACER   52 SPP" if k else "LUMEN   PERFORMANCE REVIEW"),
            fill=(193, 218, 229),
        )
        board.paste(rgb.resize((656, 369), Image.Resampling.LANCZOS), (x, y + 21))
        meta[job] = dict(
            frame=i,
            resolution=list(a.shape[:2][::-1]),
            samples=samples,
            luminance=np.percentile(a @ Y, [10, 50, 90, 99]).tolist(),
        )
board.save(out / "Performance.png")
board.resize((1020, 945)).save(raw / "Comparison.jpg", quality=96)
(out / "Frames.json").write_text(json.dumps(meta, indent=2))
