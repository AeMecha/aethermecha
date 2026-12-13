"""Build compact, attributable two-map surface tiles from verified CC0 packages."""

from pathlib import Path
from io import BytesIO
from concurrent.futures import ThreadPoolExecutor
import hashlib, json, zipfile
import numpy as np, requests
from PIL import Image, ImageFilter, ImageDraw, ImageFont

root = Path(__file__).resolve().parent
out = root / "Tiles"
out.mkdir(exist_ok=True)
assets = {
    "Coat": "Metal027",
    "Turned": "Metal009",
    "Elastomer": "Rubber002",
    "Jacket": "Plastic012A",
}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def normband(im):
    a = np.asarray(im.convert("L"), dtype="f")
    lo, hi = np.percentile(a, [2, 98])
    if hi - lo < 2:
        return np.full_like(a, 128, dtype="uint8")
    return np.uint8(np.clip(128 + (a - np.median(a)) * 193 / (hi - lo), 0, 255))


def pack(key, channels):
    color, rgh, normal = channels
    # Each scalar channel is linear data. Only the spatial luminance pattern is used, never the source palette.
    density = Image.fromarray(normband(rgh))
    microcolor = Image.fromarray(normband(color))
    broad = density.filter(ImageFilter.GaussianBlur(12))
    Image.merge("RGB", (density, microcolor, broad)).save(out / f"T_{key}_Surface.png")
    normal.convert("RGB").save(out / f"T_{key}_Normal.png")


def acquire(pair):
    key, asset = pair
    r = requests.get(
        "https://ambientcg.com/api/v2/full_json",
        params={"id": asset, "include": "downloadData"},
        timeout=30,
    )
    r.raise_for_status()
    a = next(i for i in r.json()["foundAssets"] if i["assetId"] == asset)
    url = next(
        x["downloadLink"]
        for x in a["downloadFolders"]["default"]["downloadFiletypeCategories"]["zip"]["downloads"]
        if x["attribute"] == "2K-PNG"
    )
    r = requests.get(url, timeout=120)
    r.raise_for_status()
    record = {
        "asset": asset,
        "publisher": "ambientCG",
        "method": a["creationMethod"],
        "asset_url": a["shortLink"],
        "license": "CC0 1.0",
        "license_url": "https://docs.ambientcg.com/license/",
        "package_url": url,
        "package_sha256": sha(r.content),
        "published_width_cm": a["dimensionX"] or None,
        "maps": {},
    }
    with zipfile.ZipFile(BytesIO(r.content)) as archive:
        maps = []
        for suffix in ("Color", "Roughness", "NormalDX"):
            fn = next(n for n in archive.namelist() if n.endswith("_" + suffix + ".png"))
            data = archive.read(fn)
            record["maps"][fn] = sha(data)
            maps.append(Image.open(BytesIO(data)).copy())
        pack(key, maps)
    return key, record


if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=4) as pool:
        records = dict(pool.map(acquire, assets.items()))
    scan = root.parents[1] / "Environments/RefluxCity/MaintenanceRoom/JaysQuarters/Surfaces"
    entry = json.loads((scan / "Sources.json").read_text())["Iron"]
    maps = []
    for k in ("Color", "Rough", "Normal"):
        m = entry["maps"][k]
        data = (scan / m["file"]).read_bytes()
        assert sha(data) == m["sha256"]
        maps.append(Image.open(BytesIO(data)).copy())
    pack("Casting", maps)
    records["Casting"] = {
        **entry,
        "license_url": "https://polyhaven.com/license",
        "use": "Existing project source. Iron microrelief and oxidation-free finish tint.",
    }
    (root / "Sources.json").write_text(json.dumps(records, indent=2) + "\n")
    im = Image.new("L", (1024, 192))
    d = ImageDraw.Draw(im)
    font = ImageFont.truetype("/usr/share/fonts/truetype/ibm-plex/IBMPlexMono-Medium.ttf", 56)
    d.text((16, 15), "EX-47E  /  RETURN", font=font, fill=246)
    d.text((17, 90), "06   >   >   >", font=font, fill=225)
    im.convert("RGB").save(out / "T_Return_Print.png")
