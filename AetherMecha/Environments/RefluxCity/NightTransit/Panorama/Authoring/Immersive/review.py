"""Package the matched Lumen output as rendered. No grading or time remapping."""

from pathlib import Path
import sys, json, shutil, subprocess
from PIL import Image, ImageDraw, ImageFont
import cv2, numpy as np, OpenEXR
from camera_path import START, END, MATCH, CANYON, flyby

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "Condenser04"))
from verify import ad_quad, portrait, MEDIA
from publish import DRIVE, encoding

ROOT = DRIVE / "AetherMecha/Renders/RefluxCity/NightTransit/UpperLine"
OUT = ROOT / "Immersive"
RAW = DRIVE / "UnrealProjects/AetherMecha/Saved/MovieRenders/Immersive"
A = "UrbanCanyon"
B = "ArchitecturalFlyby"
VIDEO = OUT / "Architectural_Flyby.mp4"
FRAMES = END - START


def board():
    OUT.mkdir(exist_ok=True)
    paths = [
        ROOT / "Condenser04/After_408_ungraded.png",
        OUT / "A_Urban_Canyon.png",
        OUT / "B_Architectural_Flyby.png",
    ]
    for job, dest in zip((A, B), paths[1:]):
        shutil.copyfile(RAW / job / f"{MATCH:06}.png", dest)
    paper = Image.new("RGB", (3840, 930), "#090e15")
    draw = ImageDraw.Draw(paper)

    def label(x, y, s, size, color, bold=False):
        style = "Bold" if bold else "Regular"
        font = ImageFont.truetype(
            "/usr/share/fonts/truetype/space-grotesk/SpaceGrotesk-" + style + ".ttf",
            size,
        )
        draw.text((x, y), s, font=font, fill=color, anchor="lt")

    label(42, 35, "REFLUX CITY     /     NIGHT TRANSIT", 33, "#e9f6ff", True)
    label(
        3020,
        38,
        "UPPER LINE      /      00:00:17:00      /      LUMEN      /      f11",
        25,
        "#93abc3",
    )
    for i, (src, title, caption) in enumerate(
        zip(
            paths,
            ("Original panorama", "A    Urban Canyon", "B    Architectural Flyby"),
            (
                "32 mm    /    Condenser 04",
                "27 mm    /    Upper freight corridor",
                "28 mm    /    Passenger line",
            ),
        )
    ):
        x = 42 + 1254 * i
        label(x, 105, title, 37, "#8fe3fb" if i else "#d2dae3", True)
        with Image.open(src) as pic:
            assert pic.size == (1920, 1080)
            paper.paste(
                pic.convert("RGB").resize((1248, 702), Image.Resampling.LANCZOS),
                (x, 160),
            )
        label(x, 883, caption, 25, "#a6bbcc")
    paper.save(OUT / "Camera_Comparison.png")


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
        measured = [
            float(h[cam + k])
            for k in (
                "curPos/x",
                "curPos/y",
                "curPos/z",
                "curRot/pitch",
                "curRot/yaw",
                "FinalImage/focalLength",
                "FinalImage/focalDistance",
            )
        ]
        # MRQ writes a temporal sub-sample to the camera header. Check its
        # position on the keyed linear segment and its phase in the frame.
        if job == B:
            delta = np.subtract(flyby(frame + 1), pose)
            phase = np.dot(delta, np.subtract(measured, pose)) / np.dot(delta, delta)
            assert 0.0 <= phase <= 0.10, (frame, phase)
            pose = pose + phase * delta
        assert np.allclose(pose, measured, atol=0.003, rtol=0.000001), (
            frame,
            pose,
            measured,
        )
        assert float(h[cam + "FinalImage/fstop"]) == 11
        assert abs(float(h[cam + "curRot/roll"])) < 0.0001
        return h

    check(A, MATCH, CANYON)
    samples = []
    last = None
    diffs = []
    angles = []
    window = range(326, END)
    for frame in range(START, END):
        h = check(B, frame, flyby(frame))
        img = cv2.imread(str(RAW / B / f"{frame:06}.png"))
        assert img.shape == (1080, 1920, 3)
        if last is not None:
            diffs.append(float(np.mean(cv2.absdiff(last, img))))
        if frame in window:
            m = cv2.getPerspectiveTransform(
                ad_quad(h), np.float32([[0, 0], [79, 0], [79, 119], [0, 119]])
            )
            samples.append(portrait(cv2.warpPerspective(img, m, (80, 120))))
        last = img
        angles.append(float(h["unreal/camera/curRot/yaw"]))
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
    (OUT / "Checks.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    board()
    movie()
    validate()
