"""Reuse the approved editorial conform and replace Jay's rendered shots."""
from pathlib import Path
import sys,os,subprocess
import numpy as np
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'CloudWind'))
import finish_cloud as conform
previous=conform.root
root=previous.parent/'SmoothBreeze'
conform.previous=previous
conform.root=conform.grade.root=root
def portrait():
    lo,hi=306,504
    target=root/'Jay_in_the_Clouds.mp4'
    temporary=target.with_suffix('.partial.mp4')
    rule='scale=1920:804:in_range=full:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd,format=yuv420p'
    args=['ffmpeg','-v','error','-y','-f','rawvideo','-pixel_format','rgb48le','-video_size','3840x1608','-framerate','24','-i','pipe:0','-ss',str(lo/24),'-i',str(conform.grade.mix),'-map','0:v','-map','1:a','-filter_threads','2','-vf',rule,'-c:v','libx264','-threads','5','-preset','fast','-crf','15','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv','-c:a','aac','-b:a','256k','-t',str((hi-lo)/24),'-movflags','+faststart',str(temporary)]
    p=subprocess.Popen(args,stdin=subprocess.PIPE)
    try:
        for i in range(lo,hi):
            data=conform.grade.graded(root/'Portrait'/f'{i:06d}.exr')
            np.clip(data,0,1,out=data);data*=65535;np.rint(data,out=data)
            p.stdin.write(data.astype('<u2').data)
    finally:p.stdin.close()
    if p.wait():raise RuntimeError('Could not encode Jay’s close-up')
    temporary.replace(target)
if __name__=='__main__':{'film':conform.film,'portrait':portrait}[sys.argv[1]]()
