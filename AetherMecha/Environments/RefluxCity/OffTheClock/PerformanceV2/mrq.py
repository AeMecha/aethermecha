"""Run one isolated MRQ job at a time. Handle the offscreen Linux window-exit stall."""

from pathlib import Path
import subprocess as sp, sys, time, os, signal

raw = Path("/mnt/MECHA/UnrealProjects/AetherMecha/Saved/MovieRenders/PerformanceV2")


def run(job):
    cases = {
        r[0]: int(r[2])
        for r in (l.split() for l in Path("jobs.txt").read_text().splitlines())
    }
    if job not in cases:
        raise ValueError(job)
    log = raw / (job + ".log")
    root = raw / job
    start = time.time()
    p = sp.Popen(["bash", "run.sh", job], start_new_session=True)
    completed = None
    while p.poll() is None:
        time.sleep(1)
        if not log.exists() or log.stat().st_mtime < start:
            continue
        data = log.read_text(errors="replace")
        if "Movie Pipeline completed" in data and "Recording EnginePreExit" in data:
            if completed is None:
                completed = time.monotonic()
            if time.monotonic() - completed > 12 and p.poll() is None:
                print(
                    job,
                    "completed, releasing stalled offscreen process at exit",
                    flush=True,
                )
                os.killpg(p.pid, signal.SIGTERM)
                p.wait(timeout=15)
                break
    assert log.stat().st_mtime > start
    if p.returncode and not (completed is not None and p.returncode == -signal.SIGTERM):
        raise sp.CalledProcessError(p.returncode, p.args)
    report = log.read_text(errors="replace")
    assert "Movie Pipeline completed" in report and not any(
        s in report
        for s in (
            "Fatal error!",
            "Failed to evaluate camera",
            "VK_ERROR_DEVICE_LOST",
            "Failed to compile Material for platform",
            "LogMovieRenderPipeline: Error:",
        )
    )
    count = sum(f.stat().st_mtime > start for f in root.glob("*.exr"))
    assert count == cases[job], (job, count, cases[job])


if __name__ == "__main__":
    for job in sys.argv[1:]:
        run(job)
