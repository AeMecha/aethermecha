"""Keep the actual motion negatives out of Saved cleanup and indexed by shot."""

from print_cut import RAW, OUT, parts, SHUTTERS
import tarfile, sys


def archive(job):
    t = OUT / "Linear/Reel"
    t.mkdir(exist_ok=True, parents=True)
    lo, hi, offset = parts[job.removesuffix("Depth")]
    step = 48 if job.endswith("Depth") else 96
    for start in range(lo, hi, step):
        end = min(start + step, hi)
        dest = t / f"{job}_{start:04}-{end - 1:04}.tar"
        folders = {job} | {
            name
            for (shot, i), name in SHUTTERS.items()
            if shot == job and start <= i < end
        }
        if dest.exists() and dest.stat().st_mtime_ns > max(
            (RAW / f"{s}.started").stat().st_mtime_ns for s in folders
        ):
            continue
        tmp = dest.with_suffix(".part")
        with tarfile.open(tmp, "w") as container:
            for i in range(start, end):
                folder = SHUTTERS.get((job, i), job)
                path = RAW / folder / f"{i:06}.exr"
                assert (
                    path.stat().st_mtime_ns
                    >= (RAW / (folder + ".started")).stat().st_mtime_ns
                )
                container.add(path, str(path.relative_to(RAW)))
        tmp.replace(dest)
        print(dest.name, dest.stat().st_size, flush=True)


if __name__ == "__main__":
    for job in sys.argv[1:]:
        archive(job)
