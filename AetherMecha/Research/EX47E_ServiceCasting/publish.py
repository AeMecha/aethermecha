"""Publish the matched stills with a common display transform, an independent hero frame and the attribution test."""

from pathlib import Path
import json, sys, shutil, re
from PIL import Image, ImageDraw
import numpy as np, OpenEXR

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent / "EX47E_Shin"))
from proofs import exr, font

out = here.parents[1] / "Renders/Research/EX47E_ServiceCasting"
prior = out.parent / "EX47E_Finishes"
raw = Path("/mnt/MECHA/UnrealProjects/AetherMecha/Saved/MovieRenders/EX47E_ServiceCasting")
timings = {}


def group(images, names, title):
    w, h = images[0].size
    page = Image.new("RGB", ((w + 8) * len(names) - 8, h + 94), "#141a1d")
    d = ImageDraw.Draw(page)
    d.text((18, 5), title, fill="#ecede7", font=font(32))
    for i, (im, n) in enumerate(zip(images, names)):
        x = i * (w + 8)
        d.text((x + 17, 55), n, fill="#c5ccc9", font=font(22))
        page.paste(im, (x, 88))
    return page


for view in ("Bay", "Neutral", "Grazing", "Macro"):
    src = raw / view / "000000.exr"
    dest = out / (view + ".exr")
    shutil.copyfile(src, dest)
    img, meta = exr(src)
    log = (raw / (view + ".log")).read_text()
    timings[view] = [meta, re.search(r"Movie Pipeline completed. Duration: (\S+)", log)[1]]
    if view == "Macro":
        img.save(out / "Macro.png")
        continue
    old, m = exr(prior / ("C_" + view + ".exr"))
    assert m == meta
    box = {
        "Bay": (565, 132, 1365, 966),
        "Neutral": (646, 164, 1242, 935),
        "Grazing": (288, 120, 1320, 930),
    }[view]
    group(
        [old.crop(box), img.crop(box)],
        ["C    Previous hybrid finish", "D    Revised casting and finishes"],
        view + "   /   Native-pixel inspection",
    ).save(out / (view + "_comparison.png"))
    if view == "Bay":
        group(
            [old, img],
            ["C    Previous hybrid finish", "D    Revised casting and finishes"],
            "Maintenance bay    /    Matched complete frames",
        ).save(out / "Bay_full.png")
# The diagnosis is on original C geometry across all controls, D is a separate corrective result.
box = (899, 228, 1298, 563)
sources = [
    prior / "B_Grazing.exr",
    raw / "ColorOnly/000000.exr",
    raw / "ORMOnly/000000.exr",
    raw / "MasksOnly/000000.exr",
    prior / "C_Grazing.exr",
    out / "Grazing.exr",
]
names = [
    "B  ·  Clean finish",
    "Old color only",
    "Old ORM only",
    "Old ORM and wear",
    "C  ·  All old channels",
    "D  ·  Service contacts",
]
imgs = [exr(k)[0].crop(box) for k in sources]
sheet = Image.new("RGB", (1213, 846), "#141a1d")
sheet.paste(group(imgs[:3], names[:3], "Grazing reflection   /   Channel isolation"), (0, 0))
sheet.paste(group(imgs[3:], names[3:], "Old wear mask and final replacement"), (0, 423))
sheet.save(out / "Stripe_diagnosis.png")
metrics = {}
lin = []
for k in sources:
    with OpenEXR.File(str(k)) as im:
        lin.append(im.channels()["RGBA"].pixels[box[1] : box[3], box[0] : box[2], :3].astype("f"))
for j in range(1, len(lin)):
    metrics[names[j]] = float(np.mean(abs(lin[j] - lin[0])))
(out / "Render.json").write_text(
    json.dumps(
        dict(
            path_tracer=timings,
            mean_absolute_linear_rgb_difference_from_B_in_diagnostic_crop=metrics,
        ),
        indent=2,
    )
)
