"""Conform the Kiln Gate and midnight forest pickups into the approved picture and audio master."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import os
import subprocess
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'CloudWaking'))
import publish as waking
from publish import grade,link,export,tags,viewing

root=grade.root.parent/'KilnFoundry'
old=root.parent/'EX47E_TiltServos'
grade.root=waking.directory=root
ranges=[(504,696,'Descent'),(966,1080,'Approach'),(1080,1284,'Platform'),(1440,1776,'Reveal'),(1848,1944,'Forest')]
def render_dir(i):
    return next((name for lo,hi,name in ranges if lo<=i<hi),None)
def film():
    frames=root/'Master';parts=root/'GradeSegments'
    frames.mkdir(exist_ok=True);parts.mkdir(exist_ok=True)
    def prepare(bounds):
        start,stop=bounds
        changed=False
        for i in range(start,stop):
            folder=render_dir(i)
            name=f'{i:06d}.exr'
            file=(root/folder if folder else old/'Master')/name
            if folder:
                changed=True
                for _ in range(1200):
                    if file.is_file() and time.time()-file.stat().st_mtime>2:
                        break
                    time.sleep(1)
                else: raise TimeoutError(file)
            link(file,frames/name)
        if changed:
            segment=parts/f'{start:06}.mov'
            if segment.is_file() and segment.stat().st_mtime>max((frames/f'{i:06}.exr').stat().st_mtime for i in range(start,stop)):
                return
            subprocess.run([sys.executable,__file__,str(start),str(stop)],check=True)
        else:
            link(old/'GradeSegments'/f'{start:06}.mov',parts/f'{start:06}.mov')
    spans=[(i,min(i+48,1944)) for i in range(0,1944,48)]
    with ThreadPoolExecutor(3) as pool:list(pool.map(prepare,spans))
    for _,_,name in ranges:
        log=(root/(('ForestDark' if name=='Forest' else name)+'.log')).read_text(errors='ignore')
        finished='Finished rendering last shot' in log
        assert finished,name
    manifest=parts/'concat.txt';manifest.write_text(''.join(f"file '{i:06}.mov'\n" for i,_ in spans))
    mov='AetherMecha_Opening_Dream_10bit.mov'
    master=export(mov,['-f','concat','-safe','0','-i',manifest,'-i',old/mov,'-map','0:v','-map','1:a',
        '-c','copy','-bsf:v','prores_metadata=color_primaries=bt709:color_trc=bt709:colorspace=bt709',*tags])
    movie='AetherMecha_Opening_Dream.mp4'
    export('Lhaeira_Forest_Closeup.mp4',['-ss','77','-i',master,'-t','4',*viewing,'-c:a','aac','-b:a','320k'])
    export('Kiln_Gate_Departure.mp4',['-ss','45','-i',master,'-t','8.5',*viewing,'-c:a','aac','-b:a','320k'])
    export(movie,['-i',master,'-i',old/movie,'-map','0:v','-map','1:a',*viewing,'-c:a','copy'])
if __name__=='__main__':
    if len(sys.argv)>1:grade.segment(tuple(map(int,sys.argv[1:])))
    else:film()
