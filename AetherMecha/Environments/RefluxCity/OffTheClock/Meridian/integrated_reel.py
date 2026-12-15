"""Make matched excerpts from both final, decoded movies on a single audio clock."""

import subprocess as sp
from trials import tests
from review import out, raw, parts

order = [
    "WorkshopKeys",
    "WorkshopTool",
    "WorkshopSwitch",
    "DeliveryFall",
    "DeliveryWalk",
    "SupperBack",
    "SupperBite",
]


def render():
    # Each input is explicitly tagged after conversion to the target matrix.
    # The upper band is reserved for visual timecode, outside both pictures.
    offsets = dict(
        Workshop=0,
        Delivery=parts["Workshop"],
        Supper=parts["Workshop"] + parts["Delivery"],
    )
    cmd = [
        "ffmpeg",
        "-y",
        "-v",
        "error",
        "-xerror",
        "-i",
        str(out.parent / "Foundry/Off_the_Clock.mp4"),
        "-i",
        str(out / "Off_the_Clock.mp4"),
        "-i",
        str(raw / "Clock.wav"),
    ]
    groups = []
    for i, job in enumerate(order):
        part, first, end = tests[job]
        start = offsets[part] + first
        stop = offsets[part] + end
        dur = (stop - start) / 24
        for channel in range(2):
            groups.append(
                f"[{channel}:v]trim=start_frame={start}:end_frame={stop},setpts=PTS-STARTPTS,scale=960:540:flags=lanczos[v{i}{channel}]"
            )
        groups.append(
            f"[v{i}0][v{i}1]hstack=inputs=2,pad=w=1920:h=584:x=0:y=44:color=0x0A1018,drawtext=font=DejaVuSans:text='Foundry    /    6cd4ab19':x=20:y=11:fontsize=19:fontcolor=0xbfd1db,drawtext=font=DejaVuSans:text='Meridian    /    {job}':x=980:y=11:fontsize=19:fontcolor=0xbfd1db,drawtext=font=DejaVuSansMono:timecode='{start // 86400:02d}\\:{start // 1440 % 60:02d}\\:{start // 24 % 60:02d}\\:{start % 24:02d}':r=24:x=1736:y=11:fontsize=18:fontcolor=0xbfd1db[v{i}]"
        )
        groups.append(
            f"[2:a]atrim=start_sample={start * 2000}:end_sample={stop * 2000},asetpts=PTS-STARTPTS,afade=t=in:d=0.008,afade=t=out:st={dur - 0.008}:d=0.008[a{i}]"
        )
    groups.append(
        "".join(f"[v{i}][a{i}]" for i in range(len(order)))
        + f"concat=n={len(order)}:v=1:a=1[v][a]"
    )
    temp = out / ".reel.tmp.mp4"
    cmd += [
        "-filter_complex_threads",
        "4",
        "-filter_complex",
        ";".join(groups),
        "-map",
        "[v]",
        "-map",
        "[a]",
        "-c:v",
        "libx264",
        "-threads",
        "6",
        "-preset",
        "fast",
        "-crf",
        "15",
        "-pix_fmt",
        "yuv420p",
        "-color_primaries",
        "bt709",
        "-colorspace",
        "bt709",
        "-color_trc",
        "bt709",
        "-c:a",
        "aac",
        "-b:a",
        "224k",
        "-movflags",
        "+faststart",
        str(temp),
    ]
    sp.run(cmd, check=True)
    temp.replace(out / "Before_after.mp4")


if __name__ == "__main__":
    render()
