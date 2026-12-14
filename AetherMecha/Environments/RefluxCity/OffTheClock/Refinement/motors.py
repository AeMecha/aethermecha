"""Archive the original recordings once, then decode sample-exact PCM edits."""

from audio import *
from shutil import copyfile
import hashlib


def original(prefix):
    (src,) = Path("/home/jasonr/Downloads").glob(prefix + "*Elevenlabs.mp3")
    dst = raw / src.name
    if not dst.exists():
        copyfile(src, dst)
    assert src.read_bytes() == dst.read_bytes()
    sums = raw / "SHA256SUMS"
    if dst.name not in sums.read_text():
        with sums.open("a") as f:
            f.write(
                hashlib.sha256(dst.read_bytes()).hexdigest() + "  " + dst.name + "\n"
            )
    return np.frombuffer(
        sp.check_output(
            [
                "ffmpeg",
                "-v",
                "error",
                "-i",
                str(dst),
                "-ar",
                "48000",
                "-ac",
                "2",
                "-f",
                "s16le",
                "-",
            ]
        ),
        "<i2",
    ).reshape(-1, 2)


if __name__ == "__main__":
    servo = original("SCIDoor")
    buzz = original("ELECBuzz")
    delivery = (444 - 65) * 2000
    for tag, samples in [
        ("Servo", servo),
        ("Fault", buzz[:delivery]),
        ("Coast", buzz[delivery:]),
    ]:
        print(tag, len(samples), len(samples) / 48000)
        wavfile.write(sound / (tag + ".wav"), 48000, samples)
