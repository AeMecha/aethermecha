"""Render and instrument the loaded-step take. Run Lumen first, then Path."""

from pathlib import Path
import ctypes as c
import json
import re
import subprocess
import sys
import time

here = Path(__file__).resolve().parent
drive = here.parents[2]
project = drive / "UnrealProjects/AetherMecha"
editor = drive / "Applications/UnrealEngine-5.8/Engine/Binaries/Linux/UnrealEditor-Cmd"
dest = project / "Saved/MovieRenders/EX47E_LoadTransfer"
dest.mkdir(parents=True, exist_ok=True)
folder = "/Game/AetherMecha/Research/EX47E_LoadTransfer"
out = here.parents[1] / "Renders/Research/EX47E_LoadTransfer"
nv = c.CDLL("libnvidia-ml.so.1")
gpu = c.c_void_p()
assert nv.nvmlInit_v2() == 0 and nv.nvmlDeviceGetHandleByIndex_v2(0, c.byref(gpu)) == 0


class Memory(c.Structure):
    _fields_ = [("total", c.c_ulonglong), ("free", c.c_ulonglong), ("used", c.c_ulonglong)]


class Process(c.Structure):
    _fields_ = [
        ("pid", c.c_uint),
        ("used", c.c_ulonglong),
        ("instance", c.c_uint),
        ("compute", c.c_uint),
    ]


def vram(pid):
    mem = Memory()
    assert nv.nvmlDeviceGetMemoryInfo(gpu, c.byref(mem)) == 0
    n = c.c_uint(128)
    processes = (Process * 128)()
    assert nv.nvmlDeviceGetGraphicsRunningProcesses_v2(gpu, c.byref(n), processes) == 0
    personal = max([0] + [p.used for p in processes[: n.value] if p.pid == pid and p.used < 2**60])
    return mem.used // 1048576, personal // 1048576


for job in sys.argv[1:]:
    assert job in ("Path", "Lumen")
    log = dest / (job + ".log")
    start = time.time()
    args = [
        str(editor),
        str(project / "AetherMecha.uproject"),
        folder + "/L_LoadTransfer",
        "-game",
        "-vulkan",
        "-RenderOffscreen",
        "-norenderthread",
        "-norhithread",
        "-nosound",
        "-nosplash",
        "-nop4",
        "-NoVSync",
        "-unattended",
        "-nocrashreports",
        "-windowed",
        "-resx=960",
        "-resy=540",
        "-ForceRes",
        "-ini:Engine:[/Script/Engine.RendererSettings]:r.RayTracing=True",
        "-ini:Engine:[SystemSettings]:r.Lumen.HardwareRayTracing=1",
        "-ini:Engine:[SystemSettings]:r.PathTracing=1",
        "-LevelSequence=" + folder + "/LS_LoadTransfer.LS_LoadTransfer",
        "-MoviePipelineConfig=" + folder + "/MRQ_" + job + ".MRQ_" + job,
        "-MoviePipelineLocalExecutorClass=/Script/MovieRenderPipelineCore.MoviePipelineInProcessExecutor",
        "-abslog=" + str(log),
    ]
    baseline, _ = vram(-1)
    peak, pidpeak = 0, 0
    with (dest / (job + ".out")).open("wb") as stream:
        proc = subprocess.Popen(args, stdout=stream, stderr=subprocess.STDOUT)
        while proc.poll() is None:
            total, pidmem = vram(proc.pid)
            peak, pidpeak = max(peak, total), max(pidpeak, pidmem)
            time.sleep(0.15)
    raw = log.read_text(errors="replace")
    match = re.search(r"Movie Pipeline completed\. Duration: \+(\d+):(\d+):([\d.]+)", raw)
    frames = sorted((dest / job).glob("*.exr"))
    assert (
        proc.returncode == 0
        and match
        and len(frames) == 132
        and all(f.stat().st_mtime >= start for f in frames)
    ), (job, proc.returncode, len(frames))
    assert "Failed to compile Material for platform" not in raw
    h, m, s = map(float, match.groups())
    metrics = dict(
        job=job,
        frames=len(frames),
        wall_s=round(time.time() - start, 2),
        mrq_s=3600 * h + 60 * m + s,
        adapter_before_MiB=baseline,
        adapter_peak_MiB=peak,
        renderer_peak_MiB=pidpeak,
    )
    (out / (job + "_metrics.json")).write_text(json.dumps(metrics, indent=2))
    print(metrics, flush=True)
