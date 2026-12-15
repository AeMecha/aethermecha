"""Screen the whole master at frame cadence and publish the cut and contact sheets."""

from dailies import *
import cv2
from scipy.signal import correlate


def quality():
    movie = out / "Ratchet.mp4"
    cap = cv2.VideoCapture(str(movie))
    deltas = []
    for j in range(576):
        ok, img = cap.read()
        assert ok and img.shape == (1080, 1920, 3)
        if j:
            deltas.append(float(cv2.absdiff(img, old).mean()))
        old = img
    print(
        "difference peaks, frame index",
        sorted(enumerate(deltas, 1), key=lambda z: -z[1])[:13],
    )
    assert not cap.read()[0]
    for name in ["Ratchet", "HalfSpeed"]:
        vid = out / (name + ".mp4")
        sp.run(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "stream=width,height,r_frame_rate,nb_frames,duration,sample_rate",
                vid,
            ],
            check=True,
        )
    ref = wavfile.read(r.raw / "Both.wav")[1].astype(float)
    decoded = sp.check_output(
        ["ffmpeg", "-v", "error", "-i", movie, "-vn", "-f", "s16le", "-"]
    )
    got = np.frombuffer(decoded, dtype="<i2").reshape(-1, 2)[: len(ref)].astype(float)
    for a, b in zip(np.split(ref, 2), np.split(got, 2)):
        shift = correlate(a[:, 0], b[:, 0]).argmax() - len(b) + 1
        print(
            "AAC lag samples, correlation",
            shift,
            np.corrcoef(a.ravel(), b.ravel())[0, 1],
        )
        assert shift == 0
    board("Witness", [259, 277, 292, 315, 340, 375, 441, 455, 468], 640)
    (out / "Contact.jpg").write_bytes((r.raw / "Witness.jpg").read_bytes())
    sheet = Image.new("RGB", (4 * 580, 2 * 446))
    for y, job in enumerate(["Before", "After"]):
        for x, i in enumerate(range(466, 470)):
            im = Image.fromarray(r.develop(("Workshop" + job, i), True))
            at = (x * 580, y * 446)
            tile = im.crop((732, 470, 1312, 890)) if i < 469 else im.resize((580, 326))
            sheet.paste(tile, at)
            ImageDraw.Draw(sheet).text(
                (at[0] + 10, at[1] + 426), job + "   /   " + str(i)
            )
    sheet.save(out / "Cut.png")


if __name__ == "__main__":
    quality()
