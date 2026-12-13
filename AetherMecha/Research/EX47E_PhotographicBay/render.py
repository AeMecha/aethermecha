"""Render a still gate or motion preview. Launch from the host shell."""

import ctypes as c
import json
import re
import subprocess
import sys
import time
from pathlib import Path

root = Path(__file__).resolve().parent
drive = root.parents[2]
project = drive / "UnrealProjects/AetherMecha"
editor = drive / "Applications/UnrealEngine-5.8/Engine/Binaries/Linux/UnrealEditor-Cmd"
name = root.name
out = root.parents[1] / "Renders/Research" / name
scratch = project / "Saved/MovieRenders" / name
folder = "/Game/AetherMecha/Research/" + name
scratch.mkdir(parents=True, exist_ok=True)
nv = c.CDLL("libnvidia-ml.so.1")
gpu = c.c_void_p()
assert nv.nvmlInit_v2() == nv.nvmlDeviceGetHandleByIndex_v2(0, c.byref(gpu)) == 0


class Process(c.Structure):
    _fields_ = [
        ("pid", c.c_uint),
        ("used", c.c_ulonglong),
        ("instance", c.c_uint),
        ("compute", c.c_uint),
    ]


for job in sys.argv[1:]:
    assert job in ("Still", "DepthStill", "Motion", "DepthMotion")
    if "Motion" in job:
        assert (out / "Comparison_094.jpg").exists(), "Evaluate the still before rendering motion."
    start = time.time()
    peak = 0
    log = scratch / (job + ".log")
    args = [
        str(editor),
        str(project / "AetherMecha.uproject"),
        folder + "/L_ServiceLight",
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
        "-ini:Engine:[SystemSettings]:r.PathTracing=1",
        "-LevelSequence=" + folder + "/LS_ServiceLight.LS_ServiceLight",
        "-MoviePipelineConfig=" + folder + "/MRQ_" + job + ".MRQ_" + job,
        "-MoviePipelineLocalExecutorClass=/Script/MovieRenderPipelineCore.MoviePipelineInProcessExecutor",
        "-abslog=" + str(log),
    ]
    with (scratch / (job + ".out")).open("wb") as stream:
        proc = subprocess.Popen(args, stdout=stream, stderr=subprocess.STDOUT)
        while proc.poll() is None:
            n = c.c_uint(128)
            p = (Process * 128)()
            if nv.nvmlDeviceGetGraphicsRunningProcesses_v2(gpu, c.byref(n), p) == 0:
                peak = max(
                    [peak] + [v.used for v in p[: n.value] if v.pid == proc.pid and v.used < 2**60]
                )
            time.sleep(0.25)
    raw = log.read_text(errors="replace")
    match = re.search(r"Movie Pipeline completed\. Duration: \+(\d+):(\d+):([\d.]+)", raw)
    files = sorted((scratch / job).glob("*.exr"))
    assert (
        proc.returncode == 0
        and match
        and len(files) == (1 if "Still" in job else 132)
        and all(f.stat().st_mtime > start for f in files)
    ), (job, proc.returncode, len(files))
    assert "Failed to compile Material for platform" not in raw
    h, m, s = map(float, match.groups())
    measurement = dict(
        pass_name=job,
        seconds_MRQ=h * 3600 + m * 60 + s,
        seconds_wall=round(time.time() - start, 1),
        renderer_peak_MiB=peak // 1048576,
        frames=len(files),
    )
    (out / (job + "_metrics.json")).write_text(json.dumps(measurement, indent=2))
    print(measurement, flush=True)
