"""Conform checks. The master audio packets must survive both full review exports."""

from motion import np, E, HERE, B, lo, hi, sp, json
from scipy.signal import correlate, correlation_lags


def audio(p):
    return np.frombuffer(
        sp.check_output(
            [
                "ffmpeg",
                "-v",
                "error",
                "-i",
                str(p),
                "-vn",
                "-ac",
                "1",
                "-ar",
                "24000",
                "-f",
                "f32le",
                "-",
            ]
        ),
        dtype="<f4",
    )


def inspect(p, frames):
    meta = json.loads(
        sp.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "stream=codec_type,nb_frames,r_frame_rate,width,height,duration,start_time",
                "-of",
                "json",
                str(p),
            ]
        )
    )
    v, a = meta["streams"]
    assert (
        int(v["nb_frames"]) == frames
        and v["r_frame_rate"] == "24/1"
        and v["start_time"] == a["start_time"] == "0.000000"
    )
    assert abs(float(a["duration"]) - frames / 24) < 0.022
    sp.run(
        ["ffmpeg", "-v", "error", "-xerror", "-i", str(p), "-f", "null", "-"],
        check=True,
    )
    meta["aac"] = (
        sp.check_output(
            [
                "ffmpeg",
                "-v",
                "error",
                "-i",
                str(p),
                "-map",
                "0:a",
                "-c",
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
    return meta


def main():
    orig = E.parent / "KiKi/Performance.mp4"
    results = {"Source": inspect(orig, hi - lo)}
    for film in ("Performance", "Comparison", "Hush"):
        short = film == "Hush"
        results[film] = inspect(E / (film + ".mp4"), 192 if short else hi - lo)
        if short:
            assert (
                results[film]["aac"] == inspect(E.parent / "KiKi/KiKi.mp4", 192)["aac"]
            )
        else:
            assert results[film]["aac"] == results["Source"]["aac"]
    rec = audio(HERE.parents[2] / "RecordedExchange/Source/RecordedExchange.wav")
    x = audio(E / "Performance.mp4")[: 1000 * (hi - lo)]
    y = rec[(lo - 49) * 1000 : (hi - 49) * 1000]
    assert len(y) == len(x)
    results["sampleRate"] = 24000
    results["lagSamplesAt24kHz"] = []
    for i in range(0, len(x), 24000):
        a, b = x[i : i + 24000], y[i : i + 24000]
        lag = int(correlation_lags(len(a), len(b))[np.argmax(correlate(a, b))])
        results["lagSamplesAt24kHz"].append(lag)
    print(
        results["lagSamplesAt24kHz"],
        results["Performance"]["streams"],
        results["Source"]["aac"],
    )
    assert max(map(abs, results["lagSamplesAt24kHz"])) <= 1
    bounds = y.reshape(-1, 1000)
    spec = np.abs(np.fft.rfft(bounds * np.hanning(1000), axis=1) / 500)

    def db(v):
        return np.round(10 * np.log10(v + 1e-11), 2).tolist()

    results["recordedDialogue"] = {
        "firstFrame": lo,
        "frameRmsDB": db((bounds.astype(float) ** 2).mean(axis=1)),
        "highBandDB": db((spec[:, 140:375] ** 2).sum(axis=1)),
    }
    (HERE / "Playback.json").write_text(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
