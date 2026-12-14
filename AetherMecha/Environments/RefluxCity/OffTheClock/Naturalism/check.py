"""Check all frames, sender routing and sample timing of each separate reel."""

import gzip
from review import *
from score import turns, sound, clips, split


def pcm(file):
    sr, w = wavfile.read(sound / (file + ".wav"))
    assert sr == 48000
    return w


def audit(part):
    n = parts[part]
    file = out / (part + ".mp4")
    streams = json.loads(
        sp.check_output(
            ["ffprobe", "-loglevel", "error", "-show_streams", "-of", "json", str(file)]
        )
    )["streams"]
    v, a = streams
    assert (int(v["nb_frames"]), v["avg_frame_rate"], v["width"], v["height"]) == (
        n,
        "24/1",
        1280,
        720,
    )
    assert a["sample_rate"] == "48000" and a["channels"] == 2
    assert max(abs(float(s["duration"]) - n / 24) for s in streams) < 0.001
    sp.run(
        ["ffmpeg", "-v", "error", "-xerror", "-i", str(file), "-f", "null", "-"],
        check=True,
    )
    x = np.frombuffer(
        sp.check_output(
            ["ffmpeg", "-v", "error", "-i", str(file), "-vn", "-f", "f32le", "-"]
        ),
        np.float32,
    ).reshape(-1, 2)
    original = wavfile.read(raw / (part + ".wav"))[1].astype("f") / 32768
    lag = int(
        np.argmax(correlate(x[:, 0], original[:, 0], method="fft"))
        - (len(original) - 1)
    )
    coeff = float(np.corrcoef(original.ravel(), x[: len(original)].ravel())[0, 1])
    assert abs(lag) < 12 and coeff > 0.96
    with gzip.open(raw / (part + ".json.gz"), "rt") as f:
        data = json.load(f)
    result = dict(
        duration=n / 24,
        frames=n,
        decoded_audio_offset_samples=lag,
        correlation=round(coeff, 6),
        turns=[],
    )
    for cue, clock, _ in clips[part]:
        name, trim, end = split.get(cue, (cue, 0, 1e5))
        if name not in turns:
            continue
        markers = [0] + turns[name] + [len(pcm(name)) / 48000]
        for i, (l, r) in enumerate(zip(markers, markers[1:])):
            left = max(l, trim / 24)
            right = min(r, end / 24)
            if left >= right:
                continue
            who = ["Ryder", "Jay"][(i + (name == "Reaction")) % 2]
            f1 = round(left * 24 + clock - trim)
            f2 = round(right * 24 + clock - trim)
            peaks = {}
            for actor, info in data["characters"].items():
                q = info["curves"]
                peaks[actor] = round(
                    max(
                        max(q[key][f1 + 2 : f2 - 2])
                        for key in ("MTH_A", "MTH_E", "MTH_I", "MTH_O", "MTH_U")
                    ),
                    3,
                )
            assert peaks[who] > 0.06, (part, who, i, peaks)
            assert max(v for actor, v in peaks.items() if actor != who) < 0.04, (
                part,
                who,
                i,
                peaks,
            )
            result["turns"].append(
                dict(speaker=who, local_range=[f1, f2], peak_vowels=peaks)
            )
    return result


if __name__ == "__main__":
    assert np.array_equal(np.concatenate([pcm(k) for k in split]), pcm("Dinner"))
    result = {p: audit(p) for p in sys.argv[1:] or parts}
    print(json.dumps(result, indent=1))
    if set(result) == set(parts):
        (out / "Sync.json").write_text(json.dumps(result, indent=2) + "\n")
