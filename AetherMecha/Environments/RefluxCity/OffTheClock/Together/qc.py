"""Check the final H.264 and AAC, including joins and contact shots."""

from assemble import *
from scipy.signal import correlate
import cv2, json

movie = out / title
probe = json.loads(
    sp.check_output(["ffprobe", "-v", "error", "-show_streams", "-of", "json", movie])
)
v, a = probe["streams"]
assert (int(v["nb_frames"]), v["avg_frame_rate"], v["width"], v["height"]) == (
    2316,
    "24/1",
    1920,
    1080,
)
assert int(a["sample_rate"]) == 48000 and a["channels"] == 2
for stream in (v, a):
    assert (
        float(stream["start_time"]) == 0
        and abs(float(stream["duration"]) - 96.5) < 0.001
    )
print(
    "1920 x 1080, 2316 frames at 24 fps. 48 kHz stereo. Both 96.500 s, starting at zero."
)
for line in (here / "jobs.txt").read_text().splitlines():
    job, scene, count, first = line.split()
    report = (root / (job + ".log")).read_text(errors="replace")
    assert (
        "Movie Pipeline completed" in report
        and "LogMovieRenderPipeline: Error:" not in report
    )
    assert sum(1 for f in (root / job).glob("*.exr") if ready(job, int(f.stem))) == int(
        count
    )
    print(
        job,
        count,
        "EXRs",
        report.split("Movie Pipeline completed. Duration: ")[1].splitlines()[0],
    )
bed = master()
reference = wavfile.read(root / "Review.wav")[1]
mask = np.any(reference != bed, axis=1)
idx = np.flatnonzero(mask[: 1176 * 2000])
assert idx.min() >= 626000 and idx.max() < 628430 and not np.any(mask[1560 * 2000 :])
print(
    "Changes outside the 16 s insert occur only at samples",
    idx.min(),
    "through",
    idx.max(),
)
ref = e.root / "Homeward.wav"
if ref.exists():
    assert np.array_equal(wavfile.read(ref)[1], reference[1176 * 2000 : 1560 * 2000])
    print("Homeward PCM matches across all 768000 stereo samples.")
threshold = e.root.parent / "Threshold/Homeward.wav"
if threshold.exists():
    assert threshold.read_bytes() == ref.read_bytes()
    print("Homeward WAV matches Threshold byte for byte.")
got = np.frombuffer(
    sp.check_output(["ffmpeg", "-v", "error", "-i", movie, "-vn", "-f", "f32le", "-"]),
    np.float32,
).reshape(-1, 2)
print("Decoded peak dBFS", round(float(20 * np.log10(abs(got).max())), 3))
for start, end in [
    (0, 216),
    (216, 504),
    (504, 888),
    (888, 1176),
    (1176, 1332),
    (1332, 1560),
    (1560, 1692),
    (1692, 2316),
]:
    sl = slice(start * 2000, end * 2000)
    x = got[sl]
    y = reference[sl].astype("f") / 32768
    lag = int(correlate(x[:, 0], y[:, 0], method="fft").argmax() - len(y) + 1)
    corr = float(np.corrcoef(x.ravel(), y.ravel())[0, 1])
    print(
        "Frames",
        start,
        end - 1,
        "AAC lag in samples",
        lag,
        "correlation",
        round(corr, 6),
    )
    assert lag == 0 and corr > 0.98
cap = cv2.VideoCapture(str(movie))
diff = []
for i in range(2316):
    ok, frame = cap.read()
    assert ok and frame.shape == (1080, 1920, 3)
    if i > 0:
        diff.append(float(cv2.absdiff(frame, old).mean()))
    old = frame
assert not cap.read()[0]
cap.release()
print(
    "Mean absolute change in RGB, minimum",
    round(min(diff), 4),
    "at frame",
    np.argmin(diff) + 1,
)
print(
    "Identical successive decoded frames",
    list((np.where(np.array(diff) == 0)[0] + 1).tolist()),
)
print("Mean absolute changes across selected frames")
for i in (239, 313, 469, 504, 888, 1176, 1332, 1478, 1495, 1518, 1533, 1560, 1572):
    print(i, round(diff[i - 1], 3))
