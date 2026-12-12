"""Picture-only edit handles. The song and credit clock stay at 24 fps throughout."""
from functools import lru_cache
from pathlib import Path
import math,os
from PIL import Image,ImageChops
from geography import FLOAT,CLIFF,RETURN,mark

def composite(source,work,count):
    # Time each side independently inside the dissolve. Both shots keep moving all
    # the way through; outside the handles the performance is exactly in sync.
    handles={mark(10):12,mark(18):28,mark(66):12,mark(72):25,mark(94):28,mark(137):18,
             FLOAT:37,CLIFF:32,RETURN:31,mark(315):14,mark(346):20}
    dest=work/'dissolved';dest.mkdir(exist_ok=True)
    @lru_cache(maxsize=6)
    def frame(i):
        with Image.open(source/f'{i:06}.jpeg') as src:return src.convert('RGB')
    def sample(f,lo,hi):
        f=max(lo,min(hi,f));i=math.floor(f);fraction=f-i
        if fraction<.001 or i==hi:return frame(i)
        return Image.blend(frame(i),frame(i+1),fraction)
    for center,h in handles.items():
        for i in range(center-h,center+h):
            t=(i-center+h)/(2*h-1)
            # At the beginning the outgoing film runs at native speed; at the end
            # the incoming shot has returned to native speed. Exponential handles
            # leave visible motion on both sides of the crossover.
            outprogress=(1-math.exp(-1.61*t))/(1-math.exp(-1.61))
            inprogress=1-(1-math.exp(-1.61*(1-t)))/(1-math.exp(-1.61))
            a=sample(center-h+(h-1)*outprogress,center-h,center-1)
            b=sample(center+(h-1)*inprogress,center,center+h-1)
            w=t*t*t*(10-15*t+6*t*t)
            picture=Image.blend(a,b,w)
            # A small mid-dissolve lift retains the highlights in the water.
            if center==FLOAT and .04<w<.96:
                picture=Image.blend(picture,ImageChops.screen(picture,picture),.24*w*(1-w))
            picture.save(dest/f'{i:06}.jpeg',quality=98,subsampling=0)
    for i in range(count):
        file=dest/f'{i:06}.jpeg'
        if not file.exists():file.symlink_to(source/file.name)
    return dest
