"""Develop scene-linear camera originals, test matched metadata, prepare review."""

from motion import np, cv2, HERE, read, print_frame, B, E, json, texture
from PIL import Image, ImageFont, ImageDraw
import sys, shutil

plate = E / "Linear"
plate.mkdir(parents=True, exist_ok=True)
source = E.parent / "KiKi"
metadata = json.loads((HERE.parent / "KiKi/Print.json").read_text())["826"]
records = HERE / "Print.json"
record = json.loads(records.read_text()) if records.exists() else {}


def shot(job, name):
    exr = plate / (name + ".exr")
    take = B / job / "000826.exr"
    if take.exists():
        assert take.stat().st_mtime_ns > (B / (job + ".started")).stat().st_mtime_ns
        shutil.copy2(take, exr)
    x, h = read(exr)
    assert np.isfinite(x).all() and int(h["unreal/sequenceFrameNumber"]) == 826
    data = {k: str(h[k]) if k != "size" else [x.shape[1], x.shape[0]] for k in metadata}
    if job == "PairPath":
        assert data == metadata, (data, metadata)
    record[job] = data
    img = print_frame(x, 0.85, x.shape[1] / 1920)
    if job == "ReturnPath":
        img = texture(img, 826)
    assert cv2.imwrite(str(E / (name + ".png")), img[:, :, ::-1])
    print(name, data["size"], np.percentile(img, [10, 50, 90, 99]))


def compare():
    plate = Image.new("RGB", (5120, 1552), "#0a1017")
    d = ImageDraw.Draw(plate)
    for idx, title, src, accent in [
        (0, "KiKi   /   Previous carriage", source / "Two_Shot.png", "#E2BA8B"),
        (1, "Hush   /   Lower Line", E / "Two_Shot.png", "#79D9D2"),
    ]:
        x = 2560 * idx
        photo = Image.open(src)
        assert photo.size == (2560, 1440)
        plate.paste(photo, (x, 112))
        d.rectangle((x, 108, x + 2559, 111), fill=accent)
        for left, txt, size, font, col in [
            (46, "0" + str(idx + 1), 40, "dm-mono/DMMono-Medium", accent),
            (154, title, 46, "space-grotesk/SpaceGrotesk-Medium", "#E3E9EA"),
            (
                1540,
                "NIGHT TRANSIT   /   0826    +    39 MM    /   PT 80",
                32,
                "dm-mono/DMMono-Regular",
                "#A2B8BF",
            ),
        ]:
            d.text(
                (x + left, 53),
                txt,
                fill=col,
                font=ImageFont.truetype(
                    "/usr/share/fonts/truetype/" + font + ".ttf", size
                ),
                anchor="lm",
            )
    plate.save(E / "Comparison.jpg", quality=96, subsampling=0)


if "A" in sys.argv:
    shot("PairPath", "Two_Shot")
    shot("WidePath", "Aisle")
    shot("PanePath", "Glass")
    compare()
if "B" in sys.argv:
    shot("ClosePath", "Close")
    shot("MediumPath", "Crossing")
if "C" in sys.argv:
    shot("ReturnPath", "LastShift")
records.write_text(json.dumps(record, indent=2) + "\n")
