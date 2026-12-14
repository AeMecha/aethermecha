import sys, os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "Warmth"))
from grade import read, print_frame, cv2, RAW

for folder in sys.argv[1:]:
    for p in sorted((RAW.parent / "KiKi" / folder).glob("*.exr")):
        x, h = read(p)
        im = print_frame(x, float(os.getenv("EV", ".85")), x.shape[1] / 1920)
        cv2.imwrite(str(p.with_suffix(".png")), im[:, :, ::-1])
