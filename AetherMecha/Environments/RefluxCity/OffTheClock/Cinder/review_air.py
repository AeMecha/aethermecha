from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "Purchase"))
from film import *
from source import master

base = Path(__file__).resolve().parent
r.raw = r.raw.parent / base.name
out = out.parent / base.name
from PIL import Image, ImageDraw


def sheet(name, keys, cols=3, size=410):
    page = Image.new(
        "RGB",
        (size * cols, (round(size * 9 / 16) + 15) * ((len(keys) + cols - 1) // cols)),
    )
    with ThreadPoolExecutor(5) as pool:
        for j, (key, img) in enumerate(
            zip(keys, pool.map(lambda pair: r.develop(pair, True), keys))
        ):
            xy = (j % cols * size, j // cols * (round(size * 9 / 16) + 15))
            page.paste(Image.fromarray(img).resize((size, round(size * 9 / 16))), xy)
            ImageDraw.Draw(page).text(
                (xy[0] + 5, xy[1] + round(size * 9 / 16)), str(key)
            )
    page.save(r.raw / (name + ".jpg"), quality=95)


def write(name, keys, audio):
    wavfile.write(r.raw / (name + ".wav"), 48000, audio)
    assert len(audio) == len(keys) * 2000
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        "1280x720",
        "-r",
        "24",
        "-i",
        "pipe:0",
        "-i",
        r.raw / (name + ".wav"),
        "-vf",
        "scale=out_color_matrix=bt709",
        "-pix_fmt",
        "yuv420p",
        "-c:v",
        "libx264",
        "-crf",
        "13",
        "-preset",
        "fast",
        "-threads",
        "6",
        "-color_primaries",
        "bt709",
        "-colorspace",
        "bt709",
        "-color_trc",
        "bt709",
        "-c:a",
        "aac",
        "-b:a",
        "320k",
        "-movflags",
        "+faststart",
        out / (name + ".mp4"),
    ]
    with sp.Popen(cmd, stdin=sp.PIPE) as enc, ThreadPoolExecutor(5) as pool:
        for k in range(0, len(keys), 15):
            for frame in pool.map(lambda key: r.develop(key, True), keys[k : k + 15]):
                enc.stdin.write(frame.tobytes())
    assert enc.returncode == 0


def join(a, b, outfile):
    sp.run(
        [
            "ffmpeg",
            "-y",
            "-v",
            "error",
            "-i",
            a,
            "-i",
            b,
            "-filter_complex",
            "[0:v][1:v]vstack[v]",
            "-map",
            "[v]",
            "-map",
            "1:a:0",
            "-c:a",
            "copy",
            "-pix_fmt",
            "yuv420p",
            "-c:v",
            "libx264",
            "-crf",
            "14",
            "-preset",
            "fast",
            "-threads",
            "8",
            "-movflags",
            "+faststart",
            outfile,
        ],
        check=True,
    )


if __name__ == "__main__":
    data = master()[49 * 48000 : 65 * 48000].astype(np.int32)
    data[76000:-40000] += np.concatenate(
        [
            wavfile.read(base.parent / "Aside/Sound" / f"{part}.wav")[1]
            for part in ["AlleyIn", "AlleyOut"]
        ]
    )
    assert abs(data).max() < 32768
    write(
        "Alley",
        [("DeliveryAir", k) for k in range(288, 444)]
        + [("SupperAir", k) for k in range(228)],
        data.astype(np.int16),
    )
    join(out.parent / "Accord/Alley.mp4", out / "Alley.mp4", out / "Wind.mp4")
