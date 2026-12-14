"""Check dialogue identity, cue order and per-reel sample continuity against 6cd4ab19."""

import hashlib, json, subprocess
from pathlib import Path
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
    base = root.parent / "Foundry"
    out = root.parents[3] / "Renders/RefluxCity/OffTheClock/Meridian"
    evidence = {"baseline": "6cd4ab19", "takes": {}, "PCM": {}}
    for label, pattern in sources.items():
        (src,) = raw.glob(pattern + ".mp3")
        assert digest(src) == digest(base / "Recordings" / src.name)
        wav = root / "Sound" / (label + ".wav")
        assert digest(wav) == digest(base / "Sound" / wav.name)
        evidence["takes"][label] = [src.name, digest(src), digest(wav)]
    from scipy.io import wavfile
    import numpy as np

    for f in (base / "Sound").glob("*.wav"):
        assert digest(f) == digest(root / "Sound" / f.name), f
        evidence["PCM"][f.name] = digest(f)
    for x in raw.glob("*.mp3"):
        path = Path.home() / "Downloads" / x.name
        if path.exists():
            assert digest(x) == digest(path)
    sr, clock = wavfile.read(scratch / "Clock.wav")
    original = np.concatenate(
        [wavfile.read(scratch.parent / "Foundry" / (p + ".wav"))[1] for p in parts]
    )
    assert np.array_equal(original, clock)
    evidence["samples_per_channel"] = len(clock)
    evidence["rate"] = sr
    evidence["mixed_track"] = soundhash(out / "Off_the_Clock.mp4")
    evidence["old_track"] = soundhash(out.parent / "Foundry/Off_the_Clock.mp4")
    assert evidence["mixed_track"] == evidence["old_track"]
    (out / "SoundCheck.json").write_text(json.dumps(evidence, indent=2) + "\n")
    print("Identical PCM and identical encoded audio", evidence["mixed_track"])
