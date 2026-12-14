"""Check all picture cuts and compare the motion print with Hush at the same dialogue beats."""

from develop import here, review, cut, Image, ImageDraw, ImageFont, E, np, json
from pathlib import Path
import subprocess

frames = [756, 826, 907]


def compare():
    printed = list(review.frames(cut.MOVIE, 960, frames))
    old = list(
        review.frames(E.parent / "Hush/Performance.mp4", 960, [f - 716 for f in frames])
    )
    sheet = Image.new("RGB", (2032, 1870), "#080f16")
    d = ImageDraw.Draw(sheet)
    fonts = Path("/usr/share/fonts/truetype")
    mono = ImageFont.truetype(str(fonts / "dm-mono/DMMono-Regular.ttf"), 22)
    body = ImageFont.truetype(str(fonts / "space-grotesk/SpaceGrotesk-Medium.ttf"), 30)
    d.text(
        (45, 26),
        "NIGHT TRANSIT    /    AETHERMECHA                                          24 FPS     +     MOTION PRINT",
        fill="#97b6cc",
        font=mono,
    )
    for x, label, pics in [(48, "Hush", old), (1024, "Nightglass", printed)]:
        d.text((x, 65), label, fill="#def3fa", font=body)
        for i, photo in enumerate(pics):
            top = 115 + 582 * i
            sheet.paste(photo, (x, top))
            if x == 48:
                d.text(
                    (x, top + 548), review.stamp(frames[i]), fill="#8cceda", font=mono
                )
    sheet.save(E / "In_motion.jpg", quality=96, subsampling=0)


def continuity():
    # Measure the entire carriage run, excluding the bright moving inserts and fade.
    # Track light variation between consecutive frames within shots, never across cuts.
    last = None
    jumps = []
    all_frames = 0
    ranges = [
        (15, 63),
        (116, 170),
        (170, 270),
        (270, 340),
        (506, 650),
        (650, 798),
        (798, 882),
        (882, 1098),
        (1098, 1176),
    ]
    for i, pic in enumerate(review.frames(cut.MOVIE, 256)):
        gray = np.asarray(pic.convert("L"), dtype="f")
        if any(lo < i < hi for lo, hi in ranges):
            jumps.append([round(abs(float((gray - last).mean())), 3), i])
        last = gray
        all_frames += 1
    assert all_frames == 1680
    pk = json.loads((here / "Playback.json").read_text())
    assert not pk["duplicates"]
    assert all(n <= 2 or n >= 1677 for n in pk["near_black"])
    print(
        "Largest mean luma steps within carriage angles",
        sorted(jumps, reverse=True)[:5],
    )
    assert max(jumps)[0] < 6
    digest = lambda p: (
        subprocess.check_output(
            [
                "ffmpeg",
                "-v",
                "error",
                "-i",
                str(p),
                "-map",
                "0:a",
                "-c",
                "copy",
                "-f",
                "hash",
                "-hash",
                "sha256",
                "-",
            ]
        )
        .decode()
        .strip()
    )
    assert digest(cut.MOVIE) == digest(cut.ORIGINAL)
    from playback import audio
    from scipy.signal import correlate, correlation_lags

    dialogue = audio(here.parents[2] / "RecordedExchange/Source/RecordedExchange.wav")
    # Downmix at 24 kHz, or exactly 1000 samples per film frame.
    final = audio(cut.MOVIE)[49000 : 49000 + len(dialogue)]
    assert len(final) == len(dialogue)
    offsets = []
    for i in range(0, len(dialogue), 24000):
        a, b = final[i : i + 24000], dialogue[i : i + 24000]
        offsets.append(
            int(correlation_lags(len(a), len(b))[np.argmax(correlate(a, b))])
        )
    assert max(map(abs, offsets)) <= 1
    pk.update(
        dialogue_offset_samples_24kHz=offsets,
        shot_ranges=ranges,
        peak_carriage_luminance_deltas=sorted(jumps, reverse=True)[:5],
        soundtrack=digest(cut.MOVIE),
    )
    (here / "Playback.json").write_text(json.dumps(pk, indent=2) + "\n")


if __name__ == "__main__":
    continuity()
    compare()
