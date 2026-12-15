from edit import *
from PIL import Image
from pathlib import Path

ref = root / "SupperThreshold"
if not ref.exists():
    ref.symlink_to(root.parent / "Threshold" / "Return", target_is_directory=True)


def crop(key, i):
    frame = r.develop((key, i), True)
    x = {289: 1200, 296: 1112, 303: 988, 310: 915, 315: 819, 325: 667}[i]
    return frame[48:298, x - 190 : min(x + 100, 1280)][:, :270]


result = np.vstack(
    [
        np.hstack([crop(k, i) for i in (289, 296, 303, 310, 315, 325)])
        for k in ["SupperThreshold", "SupperCeiling"]
    ]
)
Image.fromarray(result).save(root / "hair.jpg", quality=96)
