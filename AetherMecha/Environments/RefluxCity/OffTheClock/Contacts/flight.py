"""Encode the impact study only. Audio sample 0 is on the shutter strike."""

from pathlib import Path
import sys, subprocess as sp, json
from PIL import Image

root = Path(__file__).resolve().parent
pan = root.parents[1] / "NightTransit/Panorama/Authoring"
sys.path[:0] = [str(pan / "Hush"), str(pan / "Warmth")]
from motion import texture
from grade import read, print_frame, np
from states import N, duration
from scipy.signal import correlate

work = Path("/mnt/MECHA/UnrealProjects/AetherMecha/Saved/MovieRenders/Contacts/Impact")
out = root.parents[3] / "Renders/RefluxCity/OffTheClock/Contacts"
snd = root.parents[3] / "Audio/OffTheClock/EXPLReal-DroneCrash_small_met-Elevenlabs.mp3"
dest = out / "Courier_Contact.mp4"
frames = sorted(work.glob("*.exr"))
assert len(frames) == duration and snd.is_file()
with sp.Popen(
    [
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
        "1280x720",
        "-framerate",
        "24",
        "-i",
        "pipe:0",
        "-i",
        str(snd),
        "-af",
        "adelay=500:all=1,apad=pad_dur=1",
        "-t",
        str(duration / 24),
        "-c:v",
        "libx264",
        "-crf",
        "15",
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "aac",
        "-b:a",
        "256k",
        "-threads",
        "6",
        "-movflags",
        "+faststart",
        str(dest),
    ],
    stdin=sp.PIPE,
) as encoder:
    for i, p in enumerate(frames):
        a, h = read(p)
        assert (
            a.shape == (720, 1280, 3)
            and np.isfinite(a).all()
            and int(h["unreal/sequenceFrameNumber"]) == N + i
        )
        rgb = texture(print_frame(a, 0.85, a.shape[1] / 1920), i + N)
        encoder.stdin.write(rgb.tobytes())
        if i in [
            0,
            4,
            8,
            10,
            12,
            13,
            15,
            17,
            18,
            21,
            23,
            24,
            25,
            29,
            38,
            41,
            42,
            48,
            49,
            50,
            51,
            52,
            53,
            60,
            85,
            100,
            107,
        ]:
            Image.fromarray(rgb).save(work / (str(i) + ".png"))
    encoder.stdin.close()
    assert encoder.wait() == 0


def samples(p):
    return np.frombuffer(
        sp.check_output(
            [
                "ffmpeg",
                "-v",
                "error",
                "-i",
                str(p),
                "-vn",
                "-ar",
                "48000",
                "-ac",
                "1",
                "-f",
                "f32le",
                "-",
            ]
        ),
        np.float32,
    )


orig = samples(snd)
clip = samples(dest)
offset = int(np.argmax(correlate(clip, orig, mode="valid", method="fft")))
corr = float(np.corrcoef(clip[offset : offset + len(orig)], orig)[0, 1])
assert abs(offset - 24000) < 48 and corr > 0.95
r = dict(
    frames=duration,
    fps=24,
    sound=snd.name,
    offset_seconds=offset / 48000,
    correlation=corr,
)
print(r)
(out / "Sync.json").write_text(json.dumps(r, indent=2))
