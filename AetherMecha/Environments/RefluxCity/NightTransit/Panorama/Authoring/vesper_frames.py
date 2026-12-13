"""Decode the composited GIF frames and measure their light output for the sign practicals."""
import json
from pathlib import Path
from PIL import Image, ImageStat

root = Path(__file__).resolve().parents[1]
project = root.parents[4] / "UnrealProjects/AetherMecha"
directory = project / "Content/Movies/VesperAir"
directory.mkdir(parents=True, exist_ok=True)
with Image.open(root / "Source/vesper_ad_only.gif") as gif:
    duration = 0
    energy = []
    linear = [round(255 * ((i / 255 + .055) / 1.055) ** 2.4) if i > 10 else round(i / 12.92) for i in range(256)]
    for index in range(gif.n_frames):
        gif.seek(index)
        assert abs(duration - index * 62.5) < 10
        duration += gif.info["duration"]
        frame = gif.convert("RGB")
        frame.save(directory / f"Vesper_{index:04d}.png")
        rgb = ImageStat.Stat(frame.point(linear * 3)).mean
        energy.append(round(sum(a*b for a,b in zip(rgb,(.2126,.7152,.0722))) / 255, 6))
    assert duration == 4000 and len(energy) == 64
(root / "Source/VesperLight.txt").write_text(json.dumps(energy) + "\n")
