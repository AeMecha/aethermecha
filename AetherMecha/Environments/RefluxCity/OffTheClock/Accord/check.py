"""Validate the decoded comparison and the isolated alley cue."""

import sys, gzip, json, subprocess as sp, hashlib
from scipy.io import wavfile
from scipy.signal import correlate
import numpy as np
from source import film, home, scratch, master


def wav(name):
    sr, a = wavfile.read(name)
    assert sr == 48000
    return a


def check(name, samples, res):
    path = film / "Accord" / (name + ".mp4")
    v, a = json.loads(
        sp.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-of", "json", path]
        )
    )["streams"]
    assert (
        v["avg_frame_rate"] == "24/1"
        and v["width"] == res
        and v["height"] == res * 9 // 16
    )
    n = len(samples) // 2000
    assert (
        int(v["nb_frames"]) == n
        and float(v["start_time"]) == float(a["start_time"]) == 0
    )
    assert all(abs(float(k["duration"]) - n / 24) < 0.001 for k in (v, a))
    decoded = np.frombuffer(
        sp.check_output(
            ["ffmpeg", "-v", "error", "-xerror", "-i", path, "-vn", "-f", "f32le", "-"]
        ),
        np.float32,
    ).reshape(-1, 2)[: len(samples)]
    mono = decoded.mean(1)
    ref = samples.mean(1) / 32768
    offset = int(correlate(mono, ref, method="fft").argmax() + 1 - len(ref))
    coeff = float(np.corrcoef(mono, ref)[0, 1])
    assert offset == 0 and coeff > 0.998
    frames = [
        row.split(",")[-1].strip()
        for row in sp.check_output(
            [
                "ffmpeg",
                "-v",
                "error",
                "-xerror",
                "-i",
                path,
                "-an",
                "-f",
                "framemd5",
                "-",
            ]
        )
        .decode()
        .splitlines()
        if not row.startswith("#")
    ]
    assert len(frames) == n
    item = dict(
        frames=n,
        seconds=n / 24,
        fps=24,
        size=res,
        audio_sync_samples=offset,
        correlation=coeff,
    )

    def aac(clip):
        return (
            sp.check_output(
                [
                    "ffmpeg",
                    "-v",
                    "error",
                    "-i",
                    clip,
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
            .decode()
            .strip()
        )

    item["copied_audio"] = aac(path)
    assert item["copied_audio"] == aac(film / "Aside" / path.name)
    if name == "Reply":
        diff = [i for i in range(216) if frames[i] != frames[i + 216]]
        assert diff == list(range(120, 177)), diff
        item["changed_in_workshop_inclusive"] = [384 + diff[0], 384 + diff[-1]]
        item["identical_picture_pairs"] = 216 - len(diff)
    return item


def score(path):
    with gzip.open(path, "rt") as f:
        return json.load(f)


if __name__ == "__main__":
    wind = wav(scratch / "Alley.wav")
    base = master()
    cue = np.concatenate(
        [
            wav(home.parent / "Aside/Sound" / (s + ".wav"))
            for s in ["AlleyIn", "AlleyOut"]
        ]
    )
    delta = wind.astype(np.int32) - base[49 * 48000 : 65 * 48000]
    assert np.array_equal(delta, np.pad(cue, ((38 * 2000, 20 * 2000), (0, 0))))
    pcm = wav(scratch / "Both.wav")
    assert np.array_equal(pcm, np.tile(base[384 * 2000 : 600 * 2000], (2, 1)))
    result = {"Reply": check("Reply", pcm, 1920), "Alley": check("Alley", wind, 1280)}
    a = score(scratch.parent / "Aside/Ryder.json.gz")
    b = score(scratch / "Ryder.json.gz")
    for group in a:
        for k, line in a[group].items():
            changed = b[group][k]
            assert changed[:504] == line[:504] and changed[561:] == line[561:], k
    assert max(json.loads((home / "Hands.json").read_text()).values()) < 0.001
    result["nine_second_pcm_sha256"] = hashlib.sha256(
        pcm[: 9 * 48000].tobytes()
    ).hexdigest()
    print(result)
    (home / "Validation.json").write_text(json.dumps(result, indent=2) + "\n")
