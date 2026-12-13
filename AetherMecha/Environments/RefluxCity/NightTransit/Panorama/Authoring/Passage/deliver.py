"""Package the matched Lumen output as rendered. No grading or time remapping."""

from pathlib import Path
import sys, json, shutil, subprocess
from PIL import Image, ImageDraw, ImageFont
import cv2, numpy as np, OpenEXR
from take import FIRST as START, MID, LAST as MATCH, pose as flyby

END = MATCH + 1
import re

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "Condenser04"))
from verify import ad_quad, portrait, MEDIA
from publish import DRIVE, encoding, project

ROOT = DRIVE / "AetherMecha/Renders/RefluxCity/NightTransit/UpperLine"
OUT = ROOT / "PressureHouse"
RAW = DRIVE / "UnrealProjects/AetherMecha/Saved/MovieRenders/Passage"
A = "Path"
B = "Motion"
VIDEO = OUT / "Pressure_House_09.mp4"
FRAMES = END - START


CUTS = [("A", START, "Opening"), ("B", MID, "Intake"), ("C", MATCH, "City")]


def stats(job):
    log = (RAW / (job + ".log")).read_text()
    assert "LogMovieRenderPipeline: Error:" not in log
    assert "Failed to compile Material for platform" not in log
    return dict(
        duration=re.search(r"Movie Pipeline completed. Duration: (\S+)", log)[1],
        peak_device_heap_mb=max(
            float(v) for v in re.findall(r"Total Allocated .*?Peak (\d+\.\d+) MB", log)
        ),
        shadow_warnings=sorted(set(re.findall(r"Warning: \[VSM\] ([^.]+)", log))),
    )


def panel(paths, labels, caption, stem):
    w = 1120
    pic = Image.new("RGB", (w * len(paths) + 32 * (len(paths) + 1), 858), "#060C14")
    draw = ImageDraw.Draw(pic)

    def text(x, y, t, size, ink, weight="Medium", anchor="lt"):
        font = ImageFont.truetype(
            "/usr/share/fonts/truetype/space-grotesk/SpaceGrotesk-" + weight + ".ttf",
            size,
        )
        draw.text((x, y), t, font=font, fill=ink, anchor=anchor)

    text(32, 33, "REFLUX CITY    /    UPPER LINE", 30, "#74cddc", "Bold")
    text(pic.width - 32, 35, caption, 27, "#adbccb", anchor="rt")
    for i, (src, (label, foot)) in enumerate(zip(paths, labels)):
        left = 32 + (w + 32) * i
        with Image.open(src) as frame:
            assert frame.size == (1920, 1080)
            pic.paste(
                frame.convert("RGB").resize((w, 630), Image.Resampling.LANCZOS),
                (left, 146),
            )
        text(left, 89, label, 38, "#f6f3e9", "Bold")
        text(left, 799, foot, 24, "#9db7c6")
    pic.save(OUT / stem, quality=97, subsampling=0)


def board():
    OUT.mkdir(exist_ok=True, parents=True)
    names = []
    for code, f, name in CUTS:
        for ext in ("exr", "png"):
            src = RAW / (A + code) / f"{f:06}.{ext}"
            assert (
                src.stat().st_mtime >= (RAW / (A + code + ".started")).stat().st_mtime
            )
            shutil.copyfile(
                src,
                OUT / (name + ("_display_linear" if ext == "exr" else "") + "." + ext),
            )
        names.append(OUT / (name + ".png"))
    panel(
        names,
        [
            ("01    At the carriage", "271    /    Jay and Ryder under the intake"),
            (
                "02    Passing the signal",
                "340    /    Service gantry and warm interior",
            ),
            ("03    Beyond the works", "408    /    Upper Line at 17 seconds"),
        ],
        "PRESSURE HOUSE 09       /       UNREAL PATH TRACER      ·      26.5 mm",
        "Three_frames.jpg",
    )
    if (RAW / B / "000408.png").exists():
        panel(
            [ROOT / "Condenser04/After_408_ungraded.png", RAW / B / "000408.png"],
            [
                (
                    "Condenser 04    /    panorama",
                    "32 mm     ·     Original Upper Line view",
                ),
                (
                    "Pressure House 09    /    passage",
                    "26.5 mm     ·     Experimental shot",
                ),
            ],
            "LUMEN      /      FRAME 408      ·      00:00:17:00",
            "Comparison.jpg",
        )


def timed_options():
    opts = encoding()
    opts[1] = str(START / 24)
    opts[3] = str(FRAMES / 24)
    return opts


def movie():
    opts = timed_options()
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-framerate",
            "24",
            "-start_number",
            str(START),
            "-i",
            str(RAW / B / "%06d.png"),
            *opts,
            "-frames:v",
            str(FRAMES),
            str(VIDEO),
        ],
        check=True,
    )


def validate():
    # Read the EXR headers, then check the actual pictures including the
    # animated screen after it clears the roof. The VESPER loop is 16 fps.
    result = json.loads((RAW / "sequence.json").read_text())

    def header(job, frame):
        with OpenEXR.File(str(RAW / job / f"{frame:06}.exr"), header_only=True) as h:
            return dict(h.header())

    def check(job, frame, pose):
        h = header(job, frame)
        assert int(h["unreal/sequenceFrameNumber"]) == frame
        cam = "unreal/camera/"
        lens = "FinalImage/" if job == B else "PathTracer/"
        effective = float(h[cam + "shutterAngle"]) * int(
            h["unreal/aa/temporalSampleCount"]
        )
        assert abs(effective - 162.0) < 0.03, (job, effective)
        measured = [
            float(h[cam + k])
            for k in (
                "curPos/x",
                "curPos/y",
                "curPos/z",
                "curRot/pitch",
                "curRot/yaw",
                lens + "focalLength",
                lens + "focalDistance",
            )
        ]
        # MRQ writes a temporal sub-sample to the camera header. Check its
        # position on the keyed linear segment and its phase in the frame.
        if job == B or job.startswith(A):
            delta = np.subtract(flyby(frame + 1), pose)
            phase = np.dot(delta, np.subtract(measured, pose)) / np.dot(delta, delta)
            assert 0.0 <= phase <= 0.23, (frame, phase)
            pose = pose + phase * delta
        assert np.allclose(pose, measured, atol=0.003, rtol=0.000001), (
            frame,
            pose,
            measured,
        )
        assert float(h[cam + lens + "fstop"]) == 11
        assert abs(float(h[cam + "curRot/roll"])) < 0.0001
        return h

    result["render_jobs"] = {}
    for code, f, name in CUTS + [("", MATCH, B)]:
        job = A + code if code else B
        h = check(job, f, flyby(f))
        result["render_jobs"][job] = dict(
            **stats(job),
            spatial=int(h["unreal/aa/spatialSampleCount"]),
            temporal=int(h["unreal/aa/temporalSampleCount"]),
            sample_shutter_deg=float(h["unreal/camera/shutterAngle"]),
        )
    # Rectify a narrow annulus in the blade plane from each EXR camera.
    # The phase of the 14th spatial harmonic measures rotation through the fixed guard.
    t = np.arange(360, dtype="f") * (np.pi / 180)
    r = np.arange(113, 195, 6)[:, None]
    annulus = np.stack(
        np.broadcast_arrays(13808.0 + np.cos(t) * r, 773.4, 677.05 + np.sin(t) * r),
        axis=2,
    )
    blade = []
    samples = []
    last = None
    diffs = []
    angles = []
    window = range(384, END)
    for frame in range(START, END):
        h = check(B, frame, flyby(frame))
        img = cv2.imread(str(RAW / B / f"{frame:06}.png"))
        assert img.shape == (1080, 1920, 3)
        uv = project(h, annulus.reshape(-1, 3)).reshape(*annulus.shape[:2], 2)
        ring = cv2.cvtColor(
            cv2.remap(img, uv, None, cv2.INTER_LINEAR), cv2.COLOR_BGR2GRAY
        )
        blade.append(np.fft.rfft(ring.mean(axis=0))[14])
        assert np.percentile(img[::6, ::6], 98) > 70
        if last is not None:
            diffs.append(float(np.mean(cv2.absdiff(last, img))))
        if frame in window:
            m = cv2.getPerspectiveTransform(
                ad_quad(h), np.float32([[0, 0], [79, 0], [79, 119], [0, 119]])
            )
            samples.append(portrait(cv2.warpPerspective(img, m, (80, 120))))
        last = img
        angles.append(float(h["unreal/camera/curRot/yaw"]))
    travel = -np.diff(np.unwrap(np.angle(blade))) * 180 / np.pi / 14
    result["impeller"] = {
        "measured_degrees_per_frame_mean": float(travel.mean()),
        "phase_steps": len(travel),
        "apparent_reversed_steps": int((travel <= 0).sum()),
        "max_phase_step_deg": float(travel.max()),
    }
    assert np.all(travel > 0) and abs(travel.mean() - 4.35) < 0.1
    result["delta_rgb_min_median_max"] = [
        min(diffs),
        float(np.median(diffs)),
        max(diffs),
    ]
    assert min(diffs) > 0 and np.max(np.abs(np.diff(angles))) < 1
    result.update(
        source_frames=[START, END - 1],
        matched_still_frame=MATCH,
        duplicate_frames=0,
        max_pan_deg_per_frame=max(np.abs(np.diff(angles))),
    )
    refs = np.stack(
        [
            portrait(
                cv2.resize(
                    cv2.imread(str(MEDIA / f"Vesper_{k:04}.png")),
                    (80, 120),
                    interpolation=cv2.INTER_AREA,
                )
            )
            for k in range(64)
        ]
    )

    def centered(vec):
        a = np.stack(vec)
        a -= a.mean(axis=0, keepdims=True)
        return a.ravel() / max(1.0e-8, np.linalg.norm(a))

    observed = centered(samples)
    scores = [
        float(observed @ centered(refs[(np.array(window) * 2 // 3 + d) % 64]))
        for d in range(-8, 9)
    ]
    result["vesper_visible_test_frames"] = [window.start, window.stop - 1]
    result["vesper_best_offset_at_16fps"] = int(np.argmax(scores)) - 8
    result["vesper_temporal_correlation"] = max(scores)
    streams = json.loads(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-count_frames",
                "-show_entries",
                "stream=codec_name,width,height,nb_read_frames,r_frame_rate,duration,color_space,color_transfer",
                "-of",
                "json",
                str(VIDEO),
            ]
        )
    )["streams"]
    assert len(streams) == 2 and int(streams[0]["nb_read_frames"]) == FRAMES
    assert streams[0]["r_frame_rate"] == "24/1"
    assert all(abs(float(s["duration"]) - FRAMES / 24) < 0.024 for s in streams), (
        streams
    )

    def pcm(args):
        samples = subprocess.check_output(
            [
                "ffmpeg",
                "-v",
                "error",
                *args,
                "-map",
                "0:a:0",
                "-ac",
                "2",
                "-ar",
                "48000",
                "-f",
                "f32le",
                "-",
            ]
        )
        return np.frombuffer(samples, dtype="<f4")[: FRAMES * 4000]

    ref = pcm(timed_options()[:6])
    received = pcm(["-i", str(VIDEO)])
    result["video"] = streams
    result["audio_correlation_at_zero_lag"] = float(np.corrcoef(ref, received)[0, 1])
    assert result["audio_correlation_at_zero_lag"] > 0.99
    assert max(scores) > 0.6 and abs(result["vesper_best_offset_at_16fps"]) <= 1
    (OUT / "Checks.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    if sys.argv[1:] == ["--stills"]:
        board()
    elif len(sys.argv) == 1:
        board()
        movie()
        validate()
    else:
        raise SystemExit(
            "Use --stills for preflight or no arguments after motion approval."
        )
