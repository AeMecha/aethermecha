"""Contact timing checks. Decode in real time with motion sampling and inspect adjacent frames separately."""

from review import *

regions = {
    "Workshop": {"Player": (5.05, 9.11),"Ratchet": (10.62, 18.26),"Scroll": (24,27.3),"Keys": (4.9, 7.1), "Dial": (8.82, 11.24), "Switch": (20.8, 23.56)},
    "Delivery": {
        "Impact": (1.42, 3.45),
        "Rise": (5.64, 8.34),
        "Approach": (8.32, 12.4),
        "Door": (12.28, 16.69),
    },
    "Supper": {
        "Lift": (3.09, 5.3),
        "Carry": (6.35, 10.02),
        "SetDown": (10, 13.87),
        "Toppings": (22, 23.81),
        "Bite": (23.74, 27.92),
    },
}


def preview(p):
    d = out / "Actions"
    d.mkdir(exist_ok=True)
    for label, (a, b) in regions[p].items():
        video = d / (label + ".mp4")
        sp.run(
            [
                "ffmpeg",
                "-y",
                "-v",
                "error",
                "-ss",
                str(round(a * 24) / 24),
                "-i",
                out / (p + ".mp4"),
                "-t",
                str(round((b - a) * 24) / 24),
                "-crf",
                "13",
                "-preset",
                "veryfast",
                "-c:a",
                "aac",
                "-b:a",
                "256k",
                video,
            ],
            check=True,
        )
        sp.run(
            [
                "ffmpeg",
                "-y",
                "-v",
                "error",
                "-xerror",
                "-readrate",
                "1",
                "-i",
                video,
                "-filter_complex",
                "[0:v]fps=" + str(12 / (b - a)) + ",scale=288:162,tile=4x3[v]",
                "-map",
                "[v]",
                "-q:v",
                "2",
                raw / (label + ".jpg"),
                "-map",
                "0:a",
                "-f",
                "null",
                "-",
            ],
            check=True,
        )
        print(label, flush=True)


for part in sys.argv[1:]:
    preview(part)
