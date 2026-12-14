"""Stage C. Keep the five original cues intact. Use the cached Jay speech analyser."""

from pathlib import Path
import subprocess as sp, numpy as np, json, sys
from scipy.io import wavfile

root = Path(__file__).resolve().parent
raw = root.parents[3] / "Audio/OffTheClock"
sound = root / "Sound"
scratch = Path("/mnt/MECHA/UnrealProjects/AetherMecha/Saved/MovieRenders/Performance")
sources = dict(
    Work="*05_12_47*",
    Reaction="*05_31_30*",
    Dinner="*05_21_10*",
    Crash="EXPL*",
    Rotor="AERO*",
)
if __name__ == "__main__":
    scratch.mkdir(exist_ok=True, parents=True)
    sound.mkdir(exist_ok=True, parents=True)
    sys.path.insert(0, str(root.parents[1] / "DreamsTunnel/Authoring"))
    import vocal_phones as ac

    frames = {}
    for key, mask in sources.items():
        (src,) = raw.glob(mask + ".mp3")
        sp.run(
            [
                "ffmpeg",
                "-y",
                "-loglevel",
                "error",
                "-i",
                str(src),
                "-ar",
                "48000",
                str(sound / (key + ".wav")),
            ],
            check=True,
        )
        if key in ["Rotor", "Crash"]:
            continue
        ac.cache = scratch / key
        ac.cache.mkdir(exist_ok=True)
        sp.run(
            [
                "ffmpeg",
                "-y",
                "-loglevel",
                "error",
                "-i",
                str(src),
                "-ar",
                "16000",
                "-ac",
                "1",
                str(ac.cache / "vocal.wav"),
            ],
            check=True,
        )
        x, sr, vocab, p = ac.evidence()
        phones = np.array(list(sorted(vocab, key=vocab.get)))[np.argmax(p, axis=1)]
        levels = np.round(
            10 * np.log10(1e-9 + np.mean(x.reshape(-1, 160) ** 2, axis=1)), 1
        )
        from scipy.ndimage import gaussian_filter1d

        ids = np.argmax(gaussian_filter1d(p, 1.1, axis=0), axis=1)
        f = np.r_[0, np.flatnonzero(np.diff(ids)) + 1, len(ids)]
        vs = sorted(vocab, key=vocab.get)
        rows = [
            [int(a), int(b), vs[ids[a]], round(float(levels[a:b].max()), 1)]
            for a, b in zip(f, f[1:])
        ]
        frames[key] = rows
        print(
            key,
            len(rows),
            " ".join(f"{a / 100}:{ph}" for a, b, ph, db in rows if b - a > 3),
        )
    (root / "Phones.json").write_text(json.dumps(frames, indent=1))
