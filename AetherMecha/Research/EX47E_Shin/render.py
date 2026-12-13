"""Render matched EX-47E study stills with the bay's native Vulkan Path Tracer preset."""

import subprocess, sys, re, time, json
from pathlib import Path

project = Path("/mnt/MECHA/UnrealProjects/AetherMecha")
editor = Path("/mnt/MECHA/Applications/UnrealEngine-5.8/Engine/Binaries/Linux/UnrealEditor-Cmd")
base = "/Game/AetherMecha/Research/EX47E_Shin"
dest = project / "Saved/MovieRenders/EX47E_Shin"
dest.mkdir(parents=True, exist_ok=True)
pairs = [
    (version, angle)
    for angle in ("Detail", "Wide", "Neutral", "Finish")
    for version in ("Original", "Refined")
]
for version, angle in pairs:
    name = version + angle
    if sys.argv[1:] and name not in sys.argv[1:]:
        continue
    map_name = version + (angle if angle in ("Neutral", "Finish") else "")
    args = [
        str(editor),
        str(project / "AetherMecha.uproject"),
        base + "/L_" + map_name,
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
        "-LevelSequence=" + base + "/LS_" + name + ".LS_" + name,
        "-MoviePipelineConfig=" + base + "/MRQ_" + name + ".MRQ_" + name,
        "-MoviePipelineLocalExecutorClass=/Script/MovieRenderPipelineCore.MoviePipelineInProcessExecutor",
        "-abslog=" + str(dest / (name + ".log")),
    ]
    start = time.time()
    with (dest / (name + ".out")).open("wb") as stdout:
        result = subprocess.run(
            args, stdout=stdout, stderr=subprocess.STDOUT, start_new_session=True
        )
    log = (dest / (name + ".log")).read_text(errors="replace")
    assert "Movie Pipeline completed. Duration:" in log and result.returncode == 0, name
    assert (dest / name / "000000.exr").stat().st_mtime > start, name
    print(name, re.search(r"Movie Pipeline completed. Duration: (\S+)", log)[1], flush=True)
