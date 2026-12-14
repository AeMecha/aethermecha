"""Develop the full 70-second cut using the established linear print, shutters and sound."""

from pathlib import Path
import sys, os, json, shutil

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_THREAD_LIMIT"] = "5"
here = Path(__file__).resolve().parent
sys.path[:0] = [str(here.parent / "Warmth"), str(here.parent / "Hush")]
import print_cut as cut
import archive, review, motion
from grade import read, np, cv2, print_frame
from PIL import Image, ImageDraw, ImageFont

# Every spawned print worker must resolve the new directories before doing any IO.
B = cut.RAW = archive.RAW = review.RAW = cut.optics.RAW = cut.RAW.parent / "Nightglass"
E = cut.OUT = archive.OUT = review.OUT = cut.OUT.parent / "Nightglass"
cut.PRINT = B / "Print"
cut.SHUTTERS[("Coaches", 340)] = "Exchange"
cut.ORIGINAL = review.ORIGINAL = (
    E.parent / "Warmth/Night_Transit_Warmth_Within_the_Abyss.mp4"
)
cut.MOVIE = review.MOVIE = E / "Night_Transit_Nightglass.mp4"
E.mkdir(exist_ok=True, parents=True)
cv2.setNumThreads(1)


def develop(job, first=None, end=None):
    if job == "City":
        return cut.develop(job, first, end)
    start, stop, offset = cut.parts[job]
    if first is None:
        first = start
    if end is None:
        end = stop
    assert start <= first < end <= stop
    cut.PRINT.mkdir(parents=True, exist_ok=True)
    with cut.mp.get_context("spawn").Pool(5) as pool:
        rows = list(
            pool.imap(
                saloon, [(job, f, offset) for f in range(first, end)], chunksize=2
            )
        )
    (B / f"{job}.{first}-{end}.json").write_text(json.dumps(rows))
    print(job, first, end, "printed", flush=True)


def saloon(args):
    job, f, offset = args
    source = B / cut.SHUTTERS.get((job, f), job) / f"{f:06}.exr"
    rgb, h = read(source)
    assert (
        int(h["unreal/sequenceFrameNumber"]) == f
        and rgb.shape == (1080, 1920, 3)
        and np.isfinite(rgb).all()
    )
    assert [
        int(h["unreal/aa/" + k + "SampleCount"]) for k in ["spatial", "temporal"]
    ] == [1, 5]
    photo = motion.texture(print_frame(rgb, 0.8 if job == "Coaches" else 1), f + offset)
    out = cut.PRINT / f"{f + offset:06}.png"
    tmp = out.with_suffix(".part.png")
    assert cv2.imwrite(str(tmp), photo[:, :, ::-1], [cv2.IMWRITE_PNG_COMPRESSION, 1])
    tmp.replace(out)
    return [f, float(rgb.mean()), float(rgb.max()), float(photo.mean()), 0]


def stills():
    linear = E / "Linear"
    linear.mkdir(exist_ok=True)
    previous = json.loads((here.parent / "Hush/Print.json").read_text())["ReturnPath"]
    report = {}
    for job, f in [("TogetherPath", 826), ("JayPath", 578), ("RyderPath", 957)]:
        source = B / job / f"{f:06}.exr"
        negative = linear / (job + ".exr")
        if source.exists():
            assert (
                source.stat().st_mtime_ns >= (B / (job + ".started")).stat().st_mtime_ns
            )
            shutil.copy2(source, negative)
        x, h = read(negative)
        assert (
            x.shape == (1440, 2560, 3)
            and np.isfinite(x).all()
            and int(h["unreal/sequenceFrameNumber"]) == f
        )
        record = {
            k: str(h[k]) if k != "size" else [x.shape[1], x.shape[0]] for k in previous
        }
        if f == 826:
            assert record == previous, (record, previous)
        report[job] = record
        pic = motion.texture(print_frame(x, 0.85, x.shape[1] / 1920), f)
        assert cv2.imwrite(str(E / (job + ".png")), pic[:, :, ::-1])
    (here / "Print.json").write_text(json.dumps(report, indent=2) + "\n")
    comparison()


def comparison():
    plate = Image.new("RGB", (5120, 1552), "#08111b")
    pen = ImageDraw.Draw(plate)
    fonts = Path("/usr/share/fonts/truetype")
    heading = ImageFont.truetype(
        str(fonts / "space-grotesk/SpaceGrotesk-Medium.ttf"), 48
    )
    spec = ImageFont.truetype(str(fonts / "dm-mono/DMMono-Regular.ttf"), 32)
    for x, label, file, tint in [
        (0, "Hush", E.parent / "Hush/LastShift.png", "#b5c0cc"),
        (2560, "Nightglass", E / "TogetherPath.png", "#89ddea"),
    ]:
        still = Image.open(file)
        assert still.size == (2560, 1440)
        plate.paste(still, (x, 112))
        pen.text((x + 55, 52), label, anchor="lm", font=heading, fill=tint)
        pen.text(
            (x + 2500, 55),
            "NIGHT TRANSIT    /    00:34:10    /    31 MM    /    PT 72",
            anchor="rm",
            font=spec,
            fill="#b3cad6",
        )
        pen.rectangle((x, 109, x + 2559, 111), fill=tint)
    plate.save(E / "Comparison.jpg", quality=97, subsampling=0)


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        if arg == "mux":
            assert (B / "Print/000340.png").stat().st_mtime_ns >= (
                B / "Exchange/000340.exr"
            ).stat().st_mtime_ns
            cut.mux()
        elif arg == "stills":
            stills()
        elif arg == "review":
            review.analyze()
            shutil.copy2(B / "Playback.json", here / "Playback.json")
        elif arg.startswith("save:"):
            archive.archive(arg.split(":")[1])
        else:
            name, *bounds = arg.split(":")
            develop(name, *map(int, bounds))
