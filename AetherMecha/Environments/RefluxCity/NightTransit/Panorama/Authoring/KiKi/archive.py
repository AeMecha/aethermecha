"""Keep linear motion plates next to the motion study, in the existing LFS vault."""

from motion import lo, hi, E, B
import tarfile


def archive():
    reel = E / "Linear/Reel"
    reel.mkdir(parents=True, exist_ok=True)
    for start in range(lo, hi, 96):
        end = min(start + 96, hi)
        path = reel / f"Lines_{start:04}-{end - 1:04}.tar"
        temp = path.with_suffix(".part")
        with tarfile.open(temp, "w") as dst:
            for f in range(start, end):
                p = B / "Lines" / f"{f:06}.exr"
                assert p.stat().st_mtime_ns >= (B / "Lines.started").stat().st_mtime_ns
                dst.add(p, arcname=str(p.relative_to(B)))
        with tarfile.open(temp) as src:
            assert src.getnames() == [f"Lines/{f:06}.exr" for f in range(start, end)]
        temp.replace(path)


if __name__ == "__main__":
    archive()
