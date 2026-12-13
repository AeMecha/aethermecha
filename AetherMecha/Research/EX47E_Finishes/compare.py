"""Publish unaltered EXRs, matched display transforms and 1:1 extracts."""

import json, shutil, sys, re
from pathlib import Path
from PIL import Image, ImageDraw

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent / "EX47E_Shin"))
from proofs import exr, font

out = here.parents[1] / "Renders/Research/EX47E_Finishes"
raw = Path("/mnt/MECHA/UnrealProjects/AetherMecha/Saved/MovieRenders/EX47E_Finishes")
labels = ["A   Existing refined finish", "B   Authored PBR · clean", "C   PBR + baked finish"]


def triplet(images, title, name):
    w, h = images[0].size
    page = Image.new("RGB", (3 * w + 8, h + 107), "#151a1e")
    draw = ImageDraw.Draw(page)
    draw.text((18, 7), title, font=font(33), fill="#f1f3ed")
    for i, (im, s) in enumerate(zip(images, labels)):
        x = i * (w + 4)
        draw.text((x + 18, 64), s, font=font(22), fill="#bcc4c2")
        page.paste(im, (x, 102))
    page.save(out / (name + ".png"))


frames = {}
checks = {}
for angle, title in [
    ("Bay", "Maintenance bay"),
    ("Neutral", "White-light inspection"),
    ("Grazing", "Grazing reflections"),
]:
    group = []
    for v in "ABC":
        name = v + "_" + angle
        dest = out / (name + ".exr")
        shutil.copyfile(raw / name / "000000.exr", dest)
        frame, meta = exr(dest)
        frames[name] = frame
        if group:
            assert meta == checks["A_" + angle]["camera"]
        timing = re.search(
            r"Movie Pipeline completed. Duration: (\S+)", (raw / (name + ".log")).read_text()
        )[1]
        checks[name] = dict(camera=meta, mrq_duration=timing)
        group.append(frame)
    triplet(group, title + "   /   Full frames", angle + "_full")
    # Native source pixels. The neutral close-up is an optical crop of the approved fixed camera.
    box = {
        "Bay": (562, 164, 1370, 976),
        "Neutral": (678, 160, 1246, 932),
        "Grazing": (288, 120, 1320, 930),
    }[angle]
    triplet([im.crop(box) for im in group], title + "   /   Native pixels", angle + "_detail")
(out / "Camera_and_render.json").write_text(json.dumps(checks, indent=2) + "\n")
