"""Proof a selected set of linear negatives through the same print as the movie."""

from pathlib import Path
import sys, os

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "Warmth"))
from grade import read, print_frame, cv2, RAW, np

root = RAW.parent / "Nightglass"
if __name__ == "__main__":
    src = sys.argv[1]
    folder = root / src
    samples = sorted(folder.glob("*.exr"))
    w = int(os.getenv("W", "400"))
    h = w * 9 // 16
    cols = int(os.getenv("COLS", "3"))
    if len(sys.argv) > 2:
        samples = [
            min(samples, key=lambda q: abs(int(q.stem) - int(f))) for f in sys.argv[2:]
        ]
    assert samples
    sheet = np.zeros((h * ((len(samples) + cols - 1) // cols), w * cols, 3), np.uint8)
    for i, p in enumerate(samples):
        x, m = read(p)
        y = print_frame(
            x,
            0.85
            if src.endswith("Path")
            else 1.0
            if src in ("Crossing", "Runout", "Reverse")
            else 0.80,
            x.shape[1] / 1920,
        )
        t = cv2.resize(y[:, :, ::-1], (w, h), interpolation=cv2.INTER_AREA)
        cv2.putText(t, p.stem, (5, 16), 0, 0.42, (210, 210, 210), 1, cv2.LINE_AA)
        j, k = i // cols, i % cols
        sheet[j * h : j * h + h, k * w : k * w + w] = t
    cv2.imwrite(str(root / "check.jpg"), sheet, [1, 96])
