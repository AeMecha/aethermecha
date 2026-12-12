"""Conform the two waking shots onto the approved 81-second cut."""
import os
from pathlib import Path
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'Finish'))
import grade

directory = grade.root.parent / 'CloudWaking'
approved = directory.parent / 'ForestDrift'
grade.root = directory
after_hand = 294
end = 1944
tags = ['-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709']
viewing = ['-c:v','libx264','-threads','12','-preset','fast','-crf','14','-pix_fmt','yuv420p',*tags,
           '-bsf:v','h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0']

def link(source, target):
    if target.exists() and source.samefile(target):
        return
    tmp = target.with_suffix('.linking')
    tmp.unlink(missing_ok=True)
    os.link(source, tmp)
    os.replace(tmp, target)

def export(name, args):
    target = directory / name
    tmp = target.with_suffix('.partial'+target.suffix)
    subprocess.run(['ffmpeg','-v','error','-nostdin','-y',*map(str,args),'-movflags','+faststart+write_colr',str(tmp)],check=True)
    tmp.replace(target)
    return target

def publish():
    frames = directory/'Master'
    segments = directory/'GradeSegments'
    for path in (frames,segments):
        path.mkdir(parents=True,exist_ok=True)
    log = (directory/'Opening.log').read_text(errors='replace')
    if 'Finished rendering last shot' not in log:
        raise RuntimeError('Opening camera render is incomplete')
    for i in range(end):
        filename = f'{i:06d}.exr'
        src = directory/'Opening' if i<after_hand else approved/'Master'
        link(src/filename,frames/filename)
    names = []
    jobs = []
    for i in range(0,end,48):
        filename = f'{i:06d}.mov'
        names.append(filename)
        if i<after_hand:
            jobs.append((i,min(i+48,end)))
        else:
            link(approved/'GradeSegments'/filename,segments/filename)
    def encode(bounds):
        subprocess.run([sys.executable,__file__,*map(str,bounds)],check=True)
    with ThreadPoolExecutor(3) as workers:
        list(workers.map(encode,jobs))
    manifest = segments/'concat.txt'
    manifest.write_text(''.join(f"file '{name}'\n" for name in names))
    master_name = 'AetherMecha_Opening_Dream_10bit.mov'
    master = export(master_name,['-f','concat','-safe','0','-i',manifest,'-i',approved/master_name,
                        '-map','0:v:0','-map','1:a:0','-c','copy','-bsf:v',
                        'prores_metadata=color_primaries=bt709:color_trc=bt709:colorspace=bt709',*tags])
    movie = 'AetherMecha_Opening_Dream.mp4'
    export('Jay_Wakes_on_the_Cloud.mp4',['-i',master,'-t',after_hand/24,*viewing,'-c:a','aac','-b:a','320k'])
    export(movie,['-i',master,'-i',approved/movie,'-map','0:v:0','-map','1:a:0',*viewing,'-c:a','copy'])

if __name__=='__main__':
    if len(sys.argv)>1:
        grade.segment(tuple(map(int,sys.argv[1:])))
    else:
        publish()
