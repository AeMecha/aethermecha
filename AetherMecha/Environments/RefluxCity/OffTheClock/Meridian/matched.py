"""Short matched Lumen and Path Tracer motion strips, silent for inspection."""

from review import *

dest = out / "MotionCheck.mp4"
cmd = [
    "ffmpeg",
    "-v",
    "error",
    "-y",
    "-f",
    "rawvideo",
    "-pix_fmt",
    "rgb24",
    "-s",
    "1920x580",
    "-r",
    "24",
    "-i",
    "pipe:0",
    "-an",
    "-c:v",
    "libx264",
    "-pix_fmt",
    "yuv420p",
    "-crf",
    "15",
    "-movflags",
    "+faststart",
    "-vf",
    "scale=out_color_matrix=bt709",
    "-colorspace",
    "bt709",
    "-color_primaries",
    "bt709",
    "-color_trc",
    "bt709",
    str(dest),
]
proof = []
with sp.Popen(cmd, stdin=sp.PIPE) as enc:
    for part, first, count in [
        ("Workshop", 319, 16),
        ("Delivery", 51, 18),
        ("Supper", 610, 18),
    ]:
        for i in range(first, first + count):
            a = develop((part + "Review", i), finish=True)
            b = develop((part + "MotionPath", i), finish=True)
            assert b.shape == (540, 960, 3)
            sheet = np.zeros((580, 1920, 3), np.uint8)
            sheet[:40] = [10, 16, 24]
            sheet[40:, :960] = cv2.resize(a, (960, 540), interpolation=cv2.INTER_AREA)
            sheet[40:, 960:] = b
            for offset, label in [(20, "LUMEN"), (980, "PATH TRACER   /   20 SPP")]:
                cv2.putText(
                    sheet,
                    f"{part.upper()}   /   {i:03}   /   {label}",
                    (offset, 28),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.67,
                    (202, 226, 236),
                    1,
                    cv2.LINE_AA,
                )
            enc.stdin.write(sheet.tobytes())
            if i in [first, first + count // 2, first + count - 1]:
                proof.append(
                    cv2.resize(sheet, (768, 232), interpolation=cv2.INTER_AREA)
                )
    enc.stdin.close()
    assert enc.wait() == 0
Image.fromarray(np.vstack(proof)).save(raw / "Match.jpg", quality=96)
