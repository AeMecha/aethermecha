"""Frame-synchronous comparison from the current EXRs and the previous review master."""

from review import *
from trials import tests
from PIL import ImageFont

docs = out / "Trials"

tests["WorkshopPlayer"] = ("Workshop", 171, 218)
docs.mkdir(exist_ok=True)
marks = {
    "WorkshopPlayer": [178, 187, 192, 196, 199, 206],
    "WorkshopTool": [281, 305, 317, 332, 360, 407],
    "DeliveryFall": [49, 54, 59, 63, 67, 69, 74, 81],
    "WorkshopKeys": [128, 133, 136, 138, 141, 145, 149, 151],
    "WorkshopDial": [220, 225, 229, 232, 236, 242, 246, 252],
    "WorkshopSwitch": [506, 512, 521, 526, 529, 532, 536, 545],
    "DeliveryWalk": [
        140,
        153,
        158,
        162,
        169,
        175,
        184,
        200,
        212,
        221,
        236,
        260,
        278,
        297,311,345,388,407,431,
    ],
    "SupperBack": [46,78,95,110,124,137,149, 160, 166, 179, 198, 217, 232, 241, 253, 261, 267, 278],
    "SupperBite": [
        597,
        603,
        608,
        613,
        616,
        618,
        619,
        620,
        622,
        625,
        629,
        633,
        638,
        648,
        657,
        679,708,754,811,
    ],
    "SupperShadow": [350],
    "SupperWide": [759],
}


def trial(job):
    part, a, b = tests[job]
    old = out.parent / "Foundry" / (part + ".mp4")
    dest = docs / (job + ".mp4")
    oldvideo = cv2.VideoCapture(str(old))
    oldvideo.set(cv2.CAP_PROP_POS_FRAMES, a)
    cmd = [
        "ffmpeg",
        "-loglevel",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        "1920x576",
        "-framerate",
        "24",
        "-i",
        "pipe:0",
        "-ss",
        str(a / 24),
        "-t",
        str((b - a) / 24),
        "-i",
        str(raw / (part + ".wav")),
        "-map",
        "0:v",
        "-map",
        "1:a",
        "-c:v",
        "libx264",
        "-preset",
        "fast",
        "-crf",
        "15",
        "-threads",
        "5",
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-movflags",
        "+faststart",
        str(dest),
    ]
    selected = marks[job]
    sheet = Image.new("RGB", (2 * 800, len(selected) * 474), "#0b1116")
    grid = Image.new("RGB", (840, 237 * ((len(selected) + 1) // 2)), "black")
    font = ImageFont.truetype("DejaVuSans.ttf", 17)
    strip = Image.new("RGB", (1920, 576), "#0b1116")
    with sp.Popen(cmd, stdin=sp.PIPE) as enc, ThreadPoolExecutor(5) as pool:
        for i, rgb in enumerate(
            pool.map(
                partial(develop, finish=True),
                [(job, n) for n in range(a, b)],
            ),
            a,
        ):
            ok, frame = oldvideo.read()
            assert ok
            for c, im in enumerate(
                [Image.fromarray(frame[..., ::-1]), Image.fromarray(rgb)]
            ):
                label = ["6cd4ab19", "Meridian"][
                    c
                ] + f"     /     {job}     •     frame {i:03d}"
                strip.paste(im.resize((960, 540)), (960 * c, 36))
                ImageDraw.Draw(strip).rectangle(
                    (c * 960, 0, c * 960 + 959, 35), fill="#0b1116"
                )
                ImageDraw.Draw(strip).text(
                    (960 * c + 18, 7), label, font=font, fill="#abc7d3"
                )
                if i in selected:
                    j = selected.index(i)
                    sheet.paste(im.resize((800, 450)), (800 * c, j * 474 + 24))
                    ImageDraw.Draw(sheet).text(
                        (800 * c + 10, j * 474 + 1), label, font=font, fill="#abc7d3"
                    )
                    if c:
                        grid.paste(im.resize((420, 237)), (j % 2 * 420, j // 2 * 237))
            enc.stdin.write(strip.tobytes())
        enc.stdin.close()
        assert enc.wait() == 0
    oldvideo.release()
    sheet.save(docs / (job + ".jpg"), quality=95)
    grid.save(raw / (job + ".jpg"), quality=94)
    video = cv2.VideoCapture(str(dest))
    assert (
        int(video.get(cv2.CAP_PROP_FRAME_COUNT)) == b - a
        and video.get(cv2.CAP_PROP_FPS) == 24
    )
    print(job, b - a, flush=True)


if __name__ == "__main__":
    for job in sys.argv[1:] or ("WorkshopKeys","WorkshopTool","DeliveryFall","DeliveryWalk","SupperBack","SupperBite"):
        trial(job)
