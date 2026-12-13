"""Native-pixel proofs for source finishes, unique geometry masks and matching film crops."""

from pathlib import Path
import sys
from PIL import Image, ImageDraw
import numpy as np, cv2

here = Path(__file__).resolve().parent
old = here.parent / "EX47E_Shin"
sys.path.insert(0, str(old))
from proofs import exr, font

out = here.parents[1] / "Renders/Research/EX47E_Finishes"
size = 280


def sheet(name, title, rows):
    w = 36 + (size + 16) * len(rows[0][1])
    im = Image.new("RGB", (w, 90 + (size + 82) * len(rows)), "#151a1e")
    draw = ImageDraw.Draw(im)
    draw.text((18, 12), title, fill="#f1f3ed", font=font(29))
    draw.text(
        (19, 54),
        "Native pixels   /   no scaling, sharpening or contrast stretch in these crops",
        fill="#c2c9c8",
        font=font(18),
    )
    for i, (caption, cells) in enumerate(rows):
        y = 88 + (size + 82) * i
        draw.text((18, y), caption, fill="#e3e3df", font=font(22))
        for j, (label, tile) in enumerate(cells):
            assert tile.size == (size, size)
            x = 18 + (size + 16) * j
            im.paste(tile, (x, y + 36))
            draw.text((x, y + 39 + size), label, fill="#c5cfcd", font=font(16))
    im.save(out / name)


sets = [
    ("Coat", "Enamel"),
    ("Casting", "Casting"),
    ("Turned", "Machined"),
    ("Elastomer", "Rubber"),
    ("Jacket", "Sleeve"),
]
rows = []
for suffix, channel, title in [
    ("Normal", None, "Microrelief   /   tangent normals, DirectX"),
    ("Surface", "R", "Perceptual roughness   /   packed red channel"),
    ("Surface", "B", "Broad roughness variation   /   packed blue channel"),
]:
    cells = []
    for key, name in sets:
        with Image.open(here / "Tiles" / f"T_{key}_{suffix}.png") as tile:
            t = tile.crop((682, 524, 682 + size, 524 + size))
            cells.append((name, t.getchannel(channel) if channel else t))
    rows.append((title, cells))
sheet("Texture_tiles.png", "Five industrial finishes   /   native source crops", rows)
# Select a crop predominantly on the service lid and rich in real localized wear.
data = np.load(old / "BakeMesh.npz")
uv = data["uv"]
materials = data["material"]
mask = np.zeros((1024, 1024), np.uint8)
for tri in uv[materials == list(data["names"]).index("ServiceLid")]:
    xy = np.round((tri * [1, -1] + [0, 1]) * 1024).astype("int32")
    cv2.fillConvexPoly(mask, xy, 1)
atlas = {
    key: Image.open(old / "Textures" / f"T_Shin_{key}.png")
    for key in ["Color", "Normal", "ORM", "CurvatureWear"]
}
wear = np.asarray(atlas["CurvatureWear"].resize((1024, 1024)).getchannel("G"), dtype="f")
coverage = cv2.boxFilter(mask.astype("f"), -1, (70, 70))
score = cv2.boxFilter(wear, -1, (70, 70)) * (coverage > 0.72)
y, x = np.unravel_index(np.argmax(score[35:-35, 35:-35]), score[35:-35, 35:-35].shape)
box = (x * 4, y * 4, x * 4 + size, y * 4 + size)
maps = [
    ("Coating and service ink", atlas["Color"]),
    ("Stamped relief", atlas["Normal"]),
    ("Contact occlusion", atlas["ORM"].getchannel("R")),
    ("Steel exposure mask", atlas["CurvatureWear"].getchannel("G")),
    ("Sheltered deposits", atlas["CurvatureWear"].getchannel("B")),
]
film = []
for angle, v, n, x, y in [
    ("Bay", "A", "A  /  Existing", 805, 296),
    ("Bay", "B", "B  /  Authored clean", 805, 296),
    ("Bay", "C", "C  /  Hybrid", 805, 296),
    ("Grazing", "B", "B  /  Raking", 777, 448),
    ("Grazing", "C", "C  /  Raking", 777, 448),
]:
    frame, _ = exr(out / f"{v}_{angle}.exr")
    film.append((n, frame.crop((x, y, x + size, y + size))))
sheet(
    "Texture_layers.png",
    "Unique 4K service panel   /   localized layers and rendered response",
    [
        (
            "Identical atlas coordinates   /   280 × 280 texels",
            [(label, tile.crop(box)) for label, tile in maps],
        ),
        ("Path Tracer output   /   280 × 280 sensor pixels", film),
    ],
)
