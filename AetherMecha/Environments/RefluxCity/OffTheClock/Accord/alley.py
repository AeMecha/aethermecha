"""Review the corrected display across both reels using the locked wind mix."""

from compare import r, out, sp, ThreadPoolExecutor, np
from source import master, home
from scipy.io import wavfile

base = r.raw


def encode():
    audio = master()[49 * 48000 : 65 * 48000].astype(np.int32)
    air = np.concatenate(
        [
            wavfile.read(home.parent / "Aside/Sound" / f"{part}.wav")[1]
            for part in ["AlleyIn", "AlleyOut"]
        ]
    )
    audio[76000:-40000] += air
    assert abs(audio).max() < 32768
    wavfile.write(base / "Alley.wav", 48000, audio.astype(np.int16))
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
        out.parent / "Aside/Alley.mp4",
        "-map",
        "0:v:0",
        "-map",
        "1:a:0",
        "-c:a",
        "copy",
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
        "5",
        "-color_primaries",
        "bt709",
        "-colorspace",
        "bt709",
        "-color_trc",
        "bt709",
        "-movflags",
        "+faststart",
        out / "Alley.mp4",
    ]
    with sp.Popen(cmd, stdin=sp.PIPE) as enc, ThreadPoolExecutor(5) as pool:
        for dir, job, start, stop in [
            ("Meridian", "DeliveryReview", 288, 323),
            ("Accord", "DeliverySign", 323, 444),
            ("Accord", "SupperSign", 0, 202),
            ("Meridian", "SupperReview", 202, 228),
        ]:
            r.raw = base.parent / dir
            for index in range(start, stop, 15):
                for i, img in enumerate(
                    pool.map(
                        lambda k: r.develop((job, k), True),
                        range(index, min(stop, index + 15)),
                    ),
                    index,
                ):
                    assert img.shape == (720, 1280, 3)
                    if job == "DeliverySign" and i == 383:
                        r.Image.fromarray(img).save(out / "Receipt.png")
                    enc.stdin.write(img.tobytes())
        r.raw = base
    assert enc.returncode == 0


if __name__ == "__main__":
    encode()
