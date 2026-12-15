"""Save hand silhouettes and continuity frames from the same linear EXR masters."""

from edit import *
from shutil import copyfile

for name, cam, ids in [
    (
        "Profile",
        "SupperSight",
        (116, 127, 134, 140, 171, 176, 181, 185, 186, 234, 242, 257),
    ),
    (
        "Carry",
        "SupperReturn",
        (52, 116, 134, 145, 171, 180, 187, 234, 241, 257, 271, 295),
    ),
]:
    rv.sheet(
        name + "Board",
        [
            ("SupperCeiling" if cam == "SupperReturn" and i >= 283 else cam, i)
            for i in ids
        ],
        3,
        500,
    )
    copyfile(root / (name + "Board.jpg"), out / (name + ".jpg"))
