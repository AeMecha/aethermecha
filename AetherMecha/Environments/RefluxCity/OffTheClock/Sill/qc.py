"""Review decoded frames and test the two MP4s against the PCM print."""

from edit import root, out, sp, np, wavfile
import cv2
from scipy.signal import correlate

ref = wavfile.read(root / "Homeward.wav")[1].astype(float)
assert ref.shape == (384 * 2000, 2)
for name, h in [("Homeward", 720), ("Door", 1440)]:
    movie = out / (name + ".mp4")
    cap = cv2.VideoCapture(str(movie))
    assert cap.get(cv2.CAP_PROP_FPS) == 24
    deltas = []
    frames = []
    for j in range(384):
        ok, im = cap.read()
        assert ok and im.shape == (h, 1280, 3)
        if j:
            deltas.append(float(cv2.absdiff(im, old).mean()))
        old = im
        if h == 720:
            frames.append(cv2.resize(im, (144, 81), interpolation=cv2.INTER_AREA))
    assert not cap.read()[0]
    print(
        name,
        "minimum delta",
        min(deltas),
        "peaks",
        np.argsort(-np.array(deltas))[:18] + 1,
    )
    if frames:
        for first, stop in [(72, 156), (156, 228)]:
            tiles = frames[first + 156 : stop + 156]
            while len(tiles) % 10:
                tiles.append(tiles[-1])
            board = np.vstack(
                [np.hstack(tiles[i : i + 10]) for i in range(0, len(tiles), 10)]
            )
            cv2.imwrite(str(root / f"steps{first}.jpg"), board)
    pcm = sp.check_output(
        ["ffmpeg", "-v", "error", "-i", movie, "-vn", "-f", "s16le", "-"]
    )
    got = np.frombuffer(pcm, dtype="<i2").reshape(-1, 2)[: len(ref)].astype(float)
    lag = correlate(ref[:, 0], got[:, 0]).argmax() - len(got) + 1
    corr = np.corrcoef(ref.ravel(), got.ravel())[0, 1]
    print("lag, correlation", lag, corr)
    assert lag == 0 and corr > 0.995
for side in "LR":
    d = np.load(root / (side + "clear.npy")) * 10
    for a, b in (
        [(96, 155), (171, 233), (234, 271), (289, 315)]
        if side == "L"
        else [(96, 155), (171, 187), (187, 234)]
    ):
        segment = d[a - 78 : b - 77]
        print(side, a, b, "nominal clearance mm", segment.min(), segment.max())
