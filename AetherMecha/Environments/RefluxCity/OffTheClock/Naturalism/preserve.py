"""Check dialogue identity, cue order and per-reel sample continuity against 9a91eebb."""

import hashlib, json, subprocess
from audio import root, raw, scratch, sources
from blocking import parts


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def soundhash(p):
    return subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            str(p),
            "-map",
            "0:a:0",
            "-c",
            "copy",
            "-f",
            "hash",
            "-",
        ],
        text=True,
    ).strip()


if __name__ == "__main__":
    base = root.parent / "PerformanceV2"
    out = root.parents[3] / "Renders/RefluxCity/OffTheClock/Naturalism"
    evidence = {"baseline": "9a91eebb", "takes": {}, "PCM": {}}
    for label, pattern in sources.items():
        (src,) = raw.glob(pattern + ".mp3")
        assert digest(src) == digest(base / "Recordings" / src.name)
        wav = root / "Sound" / (label + ".wav")
        assert digest(wav) == digest(base / "Sound" / wav.name)
        evidence["takes"][label] = [src.name, digest(src), digest(wav)]
    for part in [*parts, "Clock"]:
        f = scratch / (part + ".wav")
        assert digest(f) == digest(scratch.parent / "PerformanceV2" / f.name)
        evidence["PCM"][part] = digest(f)
    for folder in ["PerformanceV2", "Naturalism"]:
        evidence[folder] = soundhash(out.parent / folder / "Off_the_Clock.mp4")
    assert evidence["PerformanceV2"] == evidence["Naturalism"]
    (out / "SoundCheck.json").write_text(json.dumps(evidence, indent=2) + "\n")
    print("New takes retained. Both PCM and encoded AAC match the prior cut.")
