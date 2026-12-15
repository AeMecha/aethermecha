"""Review the two encoded movies, including the first frame after each cut."""

import json
import subprocess as sp
from PIL import Image, ImageDraw, ImageFont
from finish_bar import movie, old, raw, here, out, np, cv2


def inspect(path):
    meta = json.loads(
        sp.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-of", "json", path]
        )
    )
    video, sound = meta["streams"]
    assert (
        video["width"],
        video["height"],
        video["avg_frame_rate"],
        video["nb_frames"],
    ) == (1920, 1080, "24/1", "340")
    assert (sound["sample_rate"], sound["channels"]) == ("48000", 2)
    assert float(video["start_time"]) == float(sound["start_time"]) == 0
    packet = sp.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "a:0",
            "-show_packets",
            "-show_entries",
            "packet=pts,dts,duration,data_hash",
            "-show_data_hash",
            "sha256",
            "-of",
            "json",
            path,
        ]
    )
    return json.loads(packet)["packets"]


def stream(path, vf, shape):
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-xerror",
        "-i",
        path,
        "-an",
        "-vf",
        vf,
        "-fps_mode",
        "passthrough",
        "-pix_fmt",
        "rgb24",
        "-f",
        "rawvideo",
        "pipe:1",
    ]
    buf = sp.check_output(cmd)
    return np.frombuffer(buf, dtype="uint8").reshape(-1, *shape, 3)


def compare():
    frames = [84, 163, 225, 317]
    labels = ["THE ORDER", "THE POUR", "KIKI", "THE CATCH"]
    canvas = Image.new("RGB", (1956, 2440), (10, 13, 21))
    draw = ImageDraw.Draw(canvas)

    def font(weight, px):
        return ImageFont.truetype(
            "/usr/share/fonts/truetype/noto/NotoSans-" + weight + ".ttf", px
        )

    white = (233, 239, 246)
    blue = (92, 219, 245)
    draw.text((16, 12), "THE RUBY    /    AZURE CLOUD", white, font("Bold", 32))
    draw.text(
        (1940, 15),
        "AETHERMECHA     •     24 FPS",
        blue,
        font("Regular", 24),
        anchor="ra",
    )
    for col, (path, title) in enumerate([(old, "ORIGINAL"), (movie, "AFTER HOURS")]):
        x = 16 + col * 964
        draw.text((x, 72), title, blue if col else (156, 166, 185), font("Bold", 22))
        vf = (
            "select='"
            + "+".join(f"eq(n,{n})" for n in frames)
            + "',scale=960:540:flags=lanczos"
        )
        images = stream(path, vf, (540, 960))
        assert len(images) == len(frames)
        for idx, image in enumerate(images):
            y = 116 + idx * 579
            canvas.paste(Image.fromarray(image), (x, y))
            if not col:
                frame = frames[idx]
                draw.text(
                    (x, y + 545),
                    f"{frame // 24:02d}:{frame % 24:02d}    /    {labels[idx]}",
                    white,
                    font("Regular", 17),
                )
    canvas.save(out / "Before_After.jpg", quality=96, subsampling=0)
    canvas.resize((978, 1220), Image.Resampling.LANCZOS).save(
        raw / "compare.jpg", quality=95
    )


if __name__ == "__main__":
    tests = json.loads((raw / "match.json").read_text())
    orig = inspect(old)
    assert orig and orig == inspect(movie)
    tests["identical_audio_packets_and_times"] = len(orig)
    frames = stream(movie, "scale=320:180:flags=area", (180, 320))
    assert len(frames) == 340
    tests["decoded_frames"] = len(frames)
    means = frames.mean(axis=(1, 2, 3))
    assert np.min(means) > 3
    changes = np.abs(np.diff(frames.astype(np.int16), axis=0)).mean(axis=(1, 2, 3))
    assert changes.min() > 0
    edits = sorted(int(n + 1) for n in np.argsort(changes)[-6:])
    tests["six_largest_frame_changes"] = edits
    assert edits == [row[0] for row in tests["local_cut_ranges"][1:]]
    print("Transitions", edits)
    indices = [
        0,
        2,
        43,
        44,
        85,
        131,
        132,
        142,
        169,
        200,
        209,
        210,
        225,
        239,
        240,
        260,
        261,
        275,
        290,
        302,
        306,
        307,
        321,
        339,
    ]
    contact = frames[indices]
    for i, frame in zip(indices, contact):
        cv2.putText(frame, str(i), (8, 21), 0, 0.55, (233, 239, 242), 1, cv2.LINE_AA)
    cv2.imwrite(
        str(raw / "edits.jpg"),
        np.vstack([np.hstack(contact[i : i + 4]) for i in range(0, len(indices), 4)])[
            :, :, ::-1
        ],
        [1, 96],
    )
    compare()
    (here / "Checks.json").write_text(json.dumps(tests, indent=2) + "\n")
