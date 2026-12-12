"""Publish the cloud-shot hair revision against the approved lighting cut."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'LightStudy'))
import publish_full_film as full

root = full.root.parent / 'CloudUpdraft'
previous = full.root
full.master.grade.root = root
ranges = [(0,696), (966,1080), (1284,1440), (1776,1848)]

def changes(lo, hi):
    return any(start < hi and stop > lo for start, stop in ranges)

def piece(lo):
    hi = min(lo+48, 1992)
    output = root / 'GradeSegments' / f'{lo:06}.mov'
    if not changes(lo, hi):
        full.connect(previous / 'GradeSegments' / output.name, output)
        return
    files = [root / 'Master' / f'{n:06}.exr' for n in range(lo,hi)]
    import time
    full.wait_for(lambda: all(f.is_file() and time.time()-f.stat().st_mtime>2 for f in files),
                  f'Missing native frames for {lo}')
    if output.exists() and output.stat().st_mtime > max(f.stat().st_mtime for f in files):
        return
    subprocess.run([sys.executable,__file__,'segment',str(lo),str(hi)],check=True)

def publish():
    for folder in ['Master','GradeSegments']:
        (root/folder).mkdir(exist_ok=True,parents=True)
    for frame in range(1992):
        if not changes(frame,frame+1):
            name = f'{frame:06}.exr'
            full.connect(previous/'Master'/name,root/'Master'/name)
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(piece,range(0,1992,48)))
    full.master.grade.assemble()
    # Supply a short full-resolution extract of the actual final close-up.
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-ss','12.25','-i',str(root/'AetherMecha_Opening_Dream_10bit.mov'),
                    '-t','8.75','-c:v','libx264','-threads','10','-preset','fast','-crf','16','-pix_fmt','yuv420p',
                    '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','aac','-b:a','256k',
                    '-movflags','+faststart',str(root/'Jay_Cloud_Closeup.mp4')],check=True)

if __name__ == '__main__':
    if sys.argv[1:2] == ['segment']:
        full.master.grade.segment(tuple(map(int,sys.argv[2:4])))
    else:
        publish()
