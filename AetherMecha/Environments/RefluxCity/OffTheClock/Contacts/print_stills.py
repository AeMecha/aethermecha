from pathlib import Path
import sys, json, shutil

root = Path(__file__).resolve().parent
pan = root.parents[1] / "NightTransit/Panorama/Authoring"
sys.path[:0] = [str(pan / "Hush"), str(pan / "Warmth")]
from motion import texture
from grade import read, print_frame, np, Y
from PIL import Image

job = sys.argv[1]
work = Path("/mnt/MECHA/UnrealProjects/AetherMecha/Saved/MovieRenders/Contacts") / job
save = "--print" in sys.argv
out = root.parents[3] / "Renders/RefluxCity/OffTheClock/Contacts" if save else work
out.mkdir(parents=True, exist_ok=True)
if save:
    assert job in ("HomePath", "PropsPath"), "Use HomePath for the review masters"
from states import shots

names = (
    ["Home", "Engineers", "Rig", "Doorway", "Jay", "Crown"]
    if job in ("HomePath", "HairPath")
    else [s[0] for s in shots]
)
assert len(list(work.glob("*.exr"))) == len(names)
info = {}
for i, (p, n) in enumerate(zip(sorted(work.glob("*.exr")), names)):
    a, h = read(p)
    if save:
        assert a.shape[:2] == (1440, 2560)
        assert "unreal/camera/PathTracer/focalLength" in h
        assert [
            int(h["unreal/aa/" + k + "SampleCount"]) for k in ("spatial", "temporal")
        ] == [2, 64]
    assert np.isfinite(a).all() and int(h["unreal/sequenceFrameNumber"]) == i
    rgb = texture(print_frame(a, 0.85, a.shape[1] / 1920), i)
    info[n] = {
        "frame": i,
        "size": list(a.shape),
        "linear_Y": np.quantile(a @ Y, [0.1, 0.5, 0.9, 0.99, 0.999]).tolist(),
        "metadata": {
            k: str(v)
            for k, v in h.items()
            if any(
                t in k
                for t in [
                    "focalLength",
                    "/aa/",
                    "/aperture",
                    "/sensorWidth",
                    "focusDistance",
                    "cameraName",
                ]
            )
        },
    }
    print(
        n,
        np.mean(rgb, axis=(0, 1)).round(2),
        np.max(a),
        list(info[n]["metadata"].values())[:6],
    )
    Image.fromarray(rgb).save(out / (n + ".png"))
    if save:
        (out / "Linear").mkdir(exist_ok=True)
        shutil.copyfile(p, out / "Linear" / (n + ".exr"))
(out / (job + ".json")).write_text(json.dumps(info, indent=2))
