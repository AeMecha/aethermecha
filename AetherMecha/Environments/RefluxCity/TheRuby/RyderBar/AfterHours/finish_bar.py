"""Process the linear MRQ frames with the Night Transit and Off the Clock print."""

import os, sys, subprocess as sp, shutil
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

os.environ["OPENBLAS_NUM_THREADS"] = "1"
here = Path(__file__).resolve().parent
city = here.parents[2]
sys.path.insert(0, str(city / "NightTransit/Panorama/Authoring/Hush"))
from motion import texture
from grade import read, print_frame, np, cv2

raw = Path("/mnt/MECHA/UnrealProjects/AetherMecha/Saved/MovieRenders/AfterHours")
root = city.parents[1] / "Renders/RefluxCity/TheRuby"
old = root / "SensualPrime/Ryder_Azure_Cloud.mp4"
out = root / "RyderBar/AfterHours"
movie = out / "Ryder_Azure_Cloud_After_Hours.mp4"
cv2.setNumThreads(1)


def develop(path):
    i = int(path.stem) - 2112
    a, h = read(path)
    assert np.isfinite(a).all() and int(h["unreal/sequenceFrameNumber"]) == i + 2112, (
        path
    )
    if path.parent.name in ("Print", "Service"):
        assert (
            a.shape == (1080, 1920, 3) and int(h["unreal/aa/temporalSampleCount"]) == 3
        )
    # Fixed printer lights within each cut. No frame-dependent exposure.
    gain = next(
        gain
        for end, gain in [
            (44, 0.57),
            (132, 0.90),
            (210, 0.80),
            (240, 0.74),
            (261, 0.80),
            (307, 0.83),
            (340, 0.85),
        ]
        if i < end
    )
    frame = print_frame(a, gain, a.shape[1] / 1920)
    return texture(frame, i) if path.parent.name in ("Print", "Service") else frame


def sheet(job):
    paths = sorted((raw / job).glob("*.exr"))
    assert paths
    w, h = 448, 252
    canvas = np.zeros((h * ((len(paths) + 2) // 3), w * 3, 3), np.uint8)
    with ThreadPoolExecutor(5) as pool:
        for j, frame in enumerate(pool.map(develop, paths)):
            x, y = (j % 3) * w, (j // 3) * h
            scaled = cv2.resize(frame, (w, h), interpolation=cv2.INTER_AREA)
            cv2.putText(
                scaled,
                str(int(paths[j].stem) - 2112),
                (8, 22),
                0,
                0.53,
                (235, 230, 230),
                1,
                cv2.LINE_AA,
            )
            canvas[y : y + h, x : x + w] = scaled
    cv2.imwrite(str(raw / (job + ".jpg")), canvas[:, :, ::-1], [1, 96])


def encode(use_service=False):
    dest = raw / movie.name
    paths = [raw / "Print" / f"{i:06d}.exr" for i in range(2112, 2452)]
    if use_service:
        paths[210:261] = [raw / "Service" / p.name for p in paths[210:261]]
    assert all(p.is_file() for p in paths) and old.is_file()
    cmd = [
        "ffmpeg",
        "-hide_banner",
        "-loglevel",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        "1920x1080",
        "-framerate",
        "24",
        "-i",
        "pipe:0",
        "-i",
        str(old),
        "-map",
        "0:v:0",
        "-map",
        "1:a:0",
        "-c:a",
        "copy",
        "-c:v",
        "libx264",
        "-preset",
        "slow",
        "-threads",
        "8",
        "-crf",
        "14",
        "-vf",
        "scale=out_color_matrix=bt709,format=yuv420p",
        "-colorspace",
        "bt709",
        "-color_trc",
        "bt709",
        "-color_primaries",
        "bt709",
        "-movflags",
        "+faststart",
        str(dest),
    ]
    with sp.Popen(cmd, stdin=sp.PIPE) as proc, ThreadPoolExecutor(6) as pool:
        for j in range(0, len(paths), 18):
            for frame in pool.map(develop, paths[j : j + 18]):
                proc.stdin.write(frame.tobytes())
        proc.stdin.close()
        assert proc.wait() == 0
    sp.run(
        ["ffmpeg", "-v", "error", "-xerror", "-i", dest, "-f", "null", "-"], check=True
    )

    def audio(file):
        return sp.check_output(
            [
                "ffmpeg",
                "-v",
                "error",
                "-i",
                file,
                "-map",
                "0:a:0",
                "-c:a",
                "copy",
                "-f",
                "hash",
                "-hash",
                "sha256",
                "-",
            ]
        )

    assert audio(old) == audio(dest)
    print(audio(old).decode())
    out.mkdir(exist_ok=True, parents=True)
    shutil.copyfile(dest, movie)


if __name__ == "__main__":
    for job in sys.argv[1:]:
        if job in ("Print", "WithService"):
            encode(job == "WithService")
        else:
            sheet(job)
