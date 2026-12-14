"""Review consecutive impact frames and original-time runs on the workstation."""

from review import *


def inspect(name, spans):
    for begin, n, region in spans:
        frames = []
        for i in range(begin, begin + n):
            img = Image.fromarray(develop((name + "Review", i))).crop(region)
            img.thumbnail((330, 184))
            frames.append(img)
        strip = Image.new("RGB", (4 * 330, 184 * ((n + 3) // 4)))
        for j, frame in enumerate(frames):
            strip.paste(frame, (330 * (j % 4), 184 * (j // 4)))
        strip.save(raw / f"{name}{begin}.jpg", quality=93)


if __name__ == "__main__":
    inspect(
        sys.argv[1],
        {
            "Workshop": [
                (139, 8, (405, 156, 991, 560)),
                (309, 8, (139, 65, 972, 585)),
                (230, 8, (304, 66, 680, 428)),
                (525, 8, (290, 168, 815, 640)),
            ],
            "Delivery": [
                (52, 16, (0, 0, 1280, 720)),
                (307, 8, (319, 90, 920, 585)),
                (162, 8, (280, 0, 882, 720)),
            ],
            "Supper": [
                (92, 8, (168, 120, 1096, 696)),
                (96, 12, (391, 171, 1184, 694)),
                (266, 12, (50, 42, 1200, 715)),
                (284, 16, (270, 221, 904, 674)),
                (542, 16, (100, 8, 1120, 716)),
                (583, 12, (110, 47, 1100, 690)),
                (611, 12, (184, 70, 1074, 681)),
            ],
        }[sys.argv[1]],
    )
