"""Splice the three balanced picture reels. Retain the exact approved audio stream."""

from review import *
from scipy.io import wavfile
from scipy.signal import correlate


def join():
    source = out.parent / "Refinement" / "Off_the_Clock.mp4"
    playlist = raw / "cut.ffconcat"
    audio = raw / "Clock.wav"
    target = out / "Off_the_Clock.mp4"
    temp = out / ".check.mp4"
    cues = []
    tracks = []
    cuts = {}
    frames = 0
    for name, n in parts.items():
        cuts[name] = frames
        sr, mix = wavfile.read(raw / (name + ".wav"))
        assert sr == 48000 and mix.shape == (2000 * n, 2) and mix.dtype == np.int16
        cues.append(f"file '{out}/{name}.mp4'\nduration {n / 24}\n")
        frames += n
        tracks.append(mix)
    pcm = np.concatenate(tracks)
    wavfile.write(audio, 48000, pcm)
    playlist.write_text("ffconcat version 1.0\n" + "".join(cues))
    sp.run(
        [
            "ffmpeg",
            "-y",
            "-v",
            "warning",
            "-copyts",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            playlist,
            "-i",
            source,
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-c:v",
            "copy",
            "-c:a",
            "copy",
            "-movflags",
            "+faststart",
            temp,
        ],
        check=True,
    )
    v, a = json.loads(
        sp.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-of", "json", temp]
        )
    )["streams"]
    assert (int(v["nb_frames"]), v["avg_frame_rate"], int(a["sample_rate"])) == (
        frames,
        "24/1",
        48000,
    )
    assert all(
        abs(float(s["duration"]) - frames / 24) < 0.001 and float(s["start_time"]) == 0
        for s in (v, a)
    )
    sp.run(
        ["ffmpeg", "-v", "error", "-xerror", "-i", temp, "-f", "null", "-"], check=True
    )
    signal = np.frombuffer(
        sp.check_output(
            ["ffmpeg", "-v", "error", "-i", temp, "-vn", "-f", "f32le", "-"]
        ),
        np.float32,
    ).reshape(-1, 2)
    report = dict(
        frames=frames, duration=frames / 24, start_frames=cuts, measurements={}
    )
    for section, first in cuts.items():
        ix = slice(2000 * first, 2000 * (first + parts[section]))
        ref = pcm[ix].astype("f") / 32768
        got = signal[ix]
        lag = int(
            np.argmax(correlate(got[:, 0], ref[:, 0], method="fft")) - (len(ref) - 1)
        )
        corr = float(np.corrcoef(ref.ravel(), got.ravel())[0, 1])
        assert abs(lag) < 12 and corr > 0.96
        report["measurements"][section] = dict(
            audio_offset_samples=lag, correlation=round(corr, 6)
        )

    def fingerprint(movie):
        return sp.check_output(
            [
                "ffmpeg",
                "-v",
                "error",
                "-i",
                movie,
                "-map",
                "0:a:0",
                "-c:a",
                "copy",
                "-f",
                "hash",
                "-",
            ],
            text=True,
        ).strip()

    report["approved_audio"] = fingerprint(source)
    assert report["approved_audio"] == fingerprint(temp)
    temp.replace(target)
    (out / "Integration.json").write_text(json.dumps(report, indent=2) + "\n")
    print(report)


if __name__ == "__main__":
    for part in sys.argv[1:]:
        encode(part)
    join()
