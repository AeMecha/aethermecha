"""Inspect the saved cut for dropped, duplicated or retimed frames and broken joins."""

from review import out, parts, sp, json


def decode(path):
    command = [
        "ffmpeg",
        "-v",
        "error",
        "-xerror",
        "-i",
        path,
        "-map",
        "0:v:0",
        "-pix_fmt",
        "yuv420p",
        "-f",
        "framemd5",
        "-",
    ]
    rows = sp.check_output(command, text=True).splitlines()
    assert "#tb 0: 1/24" in rows
    records = [[x.strip() for x in s.split(",")] for s in rows if not s.startswith("#")]
    assert all(int(row[2]) == i and int(row[3]) == 1 for i, row in enumerate(records))
    return [row[-1] for row in records]


if __name__ == "__main__":
    expected = []
    for name, n in parts.items():
        piece = decode(out / (name + ".mp4"))
        assert len(piece) == n
        expected += piece
    full = decode(out / "Off_the_Clock.mp4")
    assert expected == full
    assert len(decode(out / "Before_after.mp4")) == 1396
    master = json.loads((out / "Integration.json").read_text())
    assert (
        master["new_audio"]
        == json.loads((out / "SoundCheck.json").read_text())["mixed_track"]
    )
    print(
        f"{len(full)} matching decoded frames across both edits, continuous at 24 fps. Comparison verified."
    )
