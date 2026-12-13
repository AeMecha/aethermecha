"""Launch one MRQ job and sample both the render process and the whole adapter with NVML."""
from pathlib import Path
import ctypes as c, time, subprocess as sp, sys, json, re, os
from datetime import datetime
root=Path('/mnt/MECHA');project=root/'UnrealProjects/AetherMecha'
editor=root/'Applications/UnrealEngine-5.8/Engine/Binaries/Linux/UnrealEditor-Cmd'
job=sys.argv[1];assert job in ['A','B','C','Scout','Depth']
scratch=project/'Saved/MovieRenders/MechBay';scratch.mkdir(exist_ok=True,parents=True)
base='/Game/AetherMecha/Research/MechBay'
args=[str(editor),str(project/'AetherMecha.uproject'),base+'/L_ServiceBay','-game','-vulkan','-RenderOffscreen','-norenderthread','-norhithread','-nosound','-nosplash','-nop4','-NoVSync','-unattended','-nocrashreports','-windowed','-resx=960','-resy=540','-ForceRes']
if job in ('B','C'):
    args+=['-ini:Engine:[/Script/Engine.RendererSettings]:r.RayTracing=True','-ini:Engine:[SystemSettings]:r.Lumen.HardwareRayTracing=1','-ini:Engine:[SystemSettings]:r.PathTracing=1']
log=scratch/(job+'.log')
args += ['-LevelSequence='+base+'/LS_ServiceBay.LS_ServiceBay','-MoviePipelineConfig='+base+'/MRQ_'+job+'.MRQ_'+job,'-MoviePipelineLocalExecutorClass=/Script/MovieRenderPipelineCore.MoviePipelineInProcessExecutor','-abslog='+str(log)]
nv=c.CDLL('libnvidia-ml.so.1')
assert nv.nvmlInit_v2()==0
gpu=c.c_void_p()
assert nv.nvmlDeviceGetHandleByIndex_v2(0,c.byref(gpu))==0
class Memory(c.Structure):_fields_=[('total',c.c_ulonglong),('free',c.c_ulonglong),('used',c.c_ulonglong)]
class Proc(c.Structure):_fields_=[('pid',c.c_uint),('used',c.c_ulonglong),('instance',c.c_uint),('compute',c.c_uint)]
def memory():
    info=Memory();assert nv.nvmlDeviceGetMemoryInfo(gpu,c.byref(info))==0
    return info.used//1048576
def pidmem(pid):
    n=c.c_uint(256);p=(Proc*256)()
    if nv.nvmlDeviceGetGraphicsRunningProcesses_v2(gpu,c.byref(n),p):return 0
    return max([0]+[i.used//1048576 for i in p[:n.value] if i.pid==pid and i.used<2**60])
base_mem=memory();t=time.monotonic();pid_peak=total_peak=count=0
with (scratch/(job+'.out')).open('wb') as stdout:
    proc=sp.Popen(args,stdout=stdout,stderr=sp.STDOUT,start_new_session=True)
    while proc.poll() is None:
        pid_peak=max(pid_peak,pidmem(proc.pid));total_peak=max(total_peak,memory());count+=1
        time.sleep(.10)
elapsed=time.monotonic()-t
raw=log.read_text(errors='replace')
dur=re.findall(r'Movie Pipeline completed\. Duration: \+(\d+):(\d+):([\d.]+)',raw)
assert dur and pid_peak>0,(proc.returncode,dur,pid_peak)
h,m,s=map(float,dur[-1]);
paths=list((scratch/job).glob('*.exr'));assert len(paths)==1 and paths[0].stat().st_mtime>time.time()-elapsed-1,paths
metrics=dict(job=job,exit_code=proc.returncode,wall_s=round(elapsed,3),pipeline_s=3600*h+60*m+s,process_peak_MiB=pid_peak,adapter_peak_MiB=total_peak,adapter_before_MiB=base_mem,samples=count)
(scratch/(job+'.json')).write_text(json.dumps(metrics,indent=2));print(metrics)
