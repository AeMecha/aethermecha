"""Create an uninterrupted comparison with one 48 kHz source track in both columns."""

from review import raw, out, sp, np, wavfile
from proof import tests

folder = raw / "Trials"
items = [
    "WorkshopKeys",
    "WorkshopPlayer",
    "WorkshopDial",
    "WorkshopTool",
    "WorkshopSwitch",
    "DeliveryFall",
    "DeliveryWalk",
    "SupperBack",
    "SupperBite",
]
pcm, cmds = [], []
for i, name in enumerate(items):
    part, first, end = tests[name]
    rate, master = wavfile.read(raw / (part + ".wav"))
    assert rate == 48000
    section = master[first * 2000 : end * 2000].copy()
    # 8 ms fades at the artificial joins of the comparison only.
    ramp = np.linspace(0, 1, 384)[:, None]
    section[:384] = section[:384] * ramp
    section[-384:] = section[-384:] * ramp[::-1]
    pcm.append(section)
    cmds += ["-i", folder / (name + ".mp4")]
wave = raw / "compare.wav"
wavfile.write(wave, 48000, np.concatenate(pcm))
dst = out / "Before_after.mp4"
sp.run(
    [
        "ffmpeg",
        "-v",
        "error",
        "-y",
        *cmds,
        "-i",
        wave,
        "-filter_complex",
        "".join(f"[{i}:v]" for i in range(len(items)))
        + f"concat=n={len(items)}:v=1:a=0[v]",
        "-map",
        "[v]",
        "-map",
        f"{len(items)}:a",
        "-c:v",
        "libx264",
        "-preset",
        "fast",
        "-crf",
        "15",
        "-threads",
        "6",
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "aac",
        "-b:a",
        "224k",
        "-movflags",
        "+faststart",
        dst,
    ],
    check=True,
)
assert int(
    sp.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "v",
            "-show_entries",
            "stream=nb_frames",
            "-of",
            "csv=p=0",
            dst,
        ]
    )
) * 2000 == sum(map(len, pcm))
sp.run(["ffmpeg", "-v", "error", "-xerror", "-i", dst, "-f", "null", "-"], check=True)
