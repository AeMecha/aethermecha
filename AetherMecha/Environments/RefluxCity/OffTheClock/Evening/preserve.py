"""Check dialogue identity, cue order and per-reel sample continuity against 8959d4cc."""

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
    base = root.parent / "Naturalism"
    out = root.parents[3] / "Renders/RefluxCity/OffTheClock/Evening"
    evidence = {"baseline": "8959d4cc", "takes": {}, "PCM": {}}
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
        [wavfile.read(scratch.parent / "Naturalism" / (p + ".wav"))[1] for p in parts]
    )
    assert np.array_equal(original[: 196 * 2000], clock[: 196 * 2000])
    delta = np.concatenate(
        [wavfile.read(root / "Sound" / ("Deck" + p + ".wav"))[1] for p in parts]
    ).astype(float)
    from blocking import clips

    for name, start, g in clips["Workshop"][1:]:
        w = wavfile.read(root / "Sound" / (name + ".wav"))[1]
        delta[2000 * start : 2000 * start + len(w)] += g * w
    error = abs(clock.astype(float) - original - delta * 32767 / 32768).max()
    assert error < 2.1
    evidence["reconstruction_peak_lsb"] = round(float(error), 4)
    evidence["mixed_track"] = soundhash(out / "Off_the_Clock.mp4")
    (out / "SoundCheck.json").write_text(json.dumps(evidence, indent=2) + "\n")
    print(
        "All original stems unchanged. Music and two ratchet cues account for the mix delta."
    )
