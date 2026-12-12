"""Conform the locked first 77 seconds and the 4-second forest shot at 24 fps."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import os, subprocess as sp, sys,time
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[1]/'Finish'))
import grade
from finish_shoulder import conform
from flyaway_finish import finish_flyaways
root=grade.root.parent/'ForestDrift';previous=root.parent/'ForestSilk'
grade.root=root
end=1944;forest=1848

def link(source,target):
    if target.exists():
        assert os.path.samefile(source,target),target
    else:os.link(source,target)

def ff(*args):
    sp.run(['ffmpeg','-nostdin','-v','error','-y',*map(str,args)],check=True)

def publish():
    frames=root/'Master';segments=root/'GradeSegments'
    frames.mkdir(parents=True,exist_ok=True);segments.mkdir(exist_ok=True)
    for f in range(forest):
        name=f'{f:06}.exr';link(previous/'Master'/name,frames/name)
    revised=[]
    for lo in range(0,end,48):
        hi=min(end,lo+48);name=f'{lo:06}.mov'
        if hi<=forest:link(previous/'GradeSegments'/name,segments/name)
        else:revised.append((lo,hi))
    log=root/'ForestWarm.log'
    deadline=time.monotonic()+1200
    while not (log.exists() and 'Finished rendering last shot' in log.read_text(errors='ignore')
               and all((root/'ForestWarm'/f'{i:06}.exr').is_file() for i in range(forest,end))):
        if time.monotonic()>deadline:raise TimeoutError('Missing forest frames')
        time.sleep(2)
    def conform_one(i):
        name=f'{i:06}.exr'
        conform(i,previous/'Master'/name,root/'ForestWarm'/name,frames/name)
        finish_flyaways(i,frames/name,frames/name,root)
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(conform_one,range(forest,end)))
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(lambda bounds:sp.run([sys.executable,__file__,*map(str,bounds)],check=True),revised))
    parts=[segments/f'{i:06}.mov' for i in range(0,end,48)]
    manifest=segments/'concat.txt'
    manifest.write_text(''.join(f"file '{p.name}'\n" for p in parts))
    master=root/'AetherMecha_Opening_Dream_10bit.mov'
    view=root/'AetherMecha_Opening_Dream.mp4'
    md=master.with_suffix('.partial.mov');vd=view.with_suffix('.partial.mp4')
    tags=['-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709']
    ff('-f','concat','-safe','0','-i',manifest,'-i',grade.mix,'-map','0:v','-map','1:a','-c:v','copy','-bsf:v',
       'prores_metadata=color_primaries=bt709:color_trc=bt709:colorspace=bt709',*tags,'-c:a','pcm_s24le','-t','81','-movflags','+faststart+write_colr',md)
    opts=['-c:v','libx264','-threads','12','-preset','fast','-crf','14','-pix_fmt','yuv420p',*tags,
          '-bsf:v','h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0',
          '-c:a','aac','-b:a','320k','-movflags','+faststart+write_colr']
    ff('-i',md,*opts,vd)
    md.replace(master);vd.replace(view)
    clip=root/'Lhaeira_Forest_Closeup.mp4'
    preview=clip.with_suffix('.partial.mp4')
    ff('-ss','77','-i',master,*opts,preview)
    preview.replace(clip)
if __name__=='__main__':
    if len(sys.argv)>1:grade.segment(tuple(map(int,sys.argv[1:3])))
    else:publish()
