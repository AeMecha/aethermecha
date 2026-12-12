"""Conform Jay's cloud shots against the approved film and publish the hair close-up."""
import os, sys, time, subprocess
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image, ImageDraw
authoring=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(authoring/'PortraitReview'))
import comparison as review
grade=review.grade
grade.root=review.ROOT.parent/'CloudWind'
root=grade.root
previous=root.parent/'GroomEdition'
ranges=[(0,696),(966,1080),(1284,1440),(1776,1848)]
def changed(frame):return any(a<=frame<b for a,b in ranges)
def film():
    master=root/'Master';segments=root/'GradeSegments'
    for folder in (master,segments):folder.mkdir(exist_ok=True)
    for i in range(1992):
        dest=master/f'{i:06}.exr'
        if not changed(i) and not dest.exists():os.link(previous/'Master'/dest.name,dest)
    with ProcessPoolExecutor(4) as pool:
        pending=[]
        for lo in range(0,1992,48):
            hi=min(1992,lo+48)
            output=segments/f'{lo:06}.mov'
            if not any(changed(n) for n in range(lo,hi)):
                if not output.exists():os.link(previous/'GradeSegments'/output.name,output)
                continue
            files=[master/f'{i:06}.exr' for i in range(lo,hi)]
            deadline=time.time()+1200
            while not all(f.is_file() and time.time()-f.stat().st_mtime>2 for f in files):
                if time.time()>deadline:raise TimeoutError(f'Missing source frames for {lo}')
                time.sleep(2)
            if output.exists() and output.stat().st_mtime>max(f.stat().st_mtime for f in files):continue
            pending.append(pool.submit(grade.segment,(lo,hi)))
            if len(pending)>=6:pending.pop(0).result()
        for job in pending:job.result()
    grade.assemble()
def portrait():
    label_h=52;w=1100;crop=(775,0,2750,1350)
    h=round(w*(crop[3]-crop[1])/(crop[2]-crop[0]))
    board=Image.new('RGB',(w*2+8,h+label_h),(19,21,26))
    draw=ImageDraw.Draw(board)
    for j,(name,directory) in enumerate((('Previous groom',review.ROOT/'Frames/JayAfter'),('Revised groom',root/'Portrait'))):
        full=review.display_image(directory/'000390.exr')
        x=j*(w+8);draw.text((x+20,10),name,font=review.font(24),fill=(234,236,241))
        board.paste(review.fitcrop(full,crop,w,h),(x,label_h))
    board.save(root/'Jay_Cloud_Hair_Comparison.png',icc_profile=review.profile)
    # Preserve the film's ACES grade and original cloud-shot mix in the excerpt.
    lo,hi=306,504
    dest=root/'Jay_in_the_Clouds.mp4';draft=dest.with_suffix('.partial.mp4')
    cmd=['ffmpeg','-y','-nostdin','-loglevel','error','-f','rawvideo','-pixel_format','rgb48le','-video_size','3840x1608','-framerate','24','-i','pipe:0','-ss',str(lo/24),'-i',str(grade.mix),'-map','0:v','-map','1:a','-filter_threads','2','-vf','scale=1920:804:in_range=full:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd,format=yuv420p','-c:v','libx264','-threads','5','-preset','fast','-crf','15','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv','-c:a','aac','-b:a','256k','-t',str((hi-lo)/24),'-movflags','+faststart',str(draft)]
    p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    try:
        for i in range(lo,hi):
            data=grade.graded(root/'Portrait'/f'{i:06}.exr')
            np.clip(data,0,1,out=data);data*=65535;np.rint(data,out=data)
            p.stdin.write(data.astype('<u2').data)
    finally:p.stdin.close()
    if p.wait():raise RuntimeError('Close-up encode failed')
    draft.replace(dest)
if __name__=='__main__':{'film':film,'portrait':portrait}[sys.argv[1]]()
