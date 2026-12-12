"""Conform just the lower right-side hair from the supersampled beauty pass."""
from pathlib import Path
import os
import numpy as np
import OpenImageIO as oiio

# The eyes in the approved camera frame, measured at 1680 x 704. The mask stays
# with her head as the camera travels, and covers the air around the loose wisps.
EYE_MARKS = [
    [36, 751.92, 339.538, 835.05, 346.704],
    [40, 745.037, 339.689, 835.045, 348.699],
    [44, 739.796, 339.175, 838.629, 349.311],
    [48, 738.241, 338.019, 845.513, 348.937],
    [52, 741.641, 338.093, 856.431, 349.457],
    [56, 752.02, 337.098, 875.593, 347.315],
    [60, 762.171, 335.243, 895.606, 343.378],
    [64, 759.62, 340.466, 901.863, 347.44],
    [68, 744.631, 351.103, 894.989, 357.989],
    [72, 727.511, 358.631, 886.414, 365.604],
    [76, 708.038, 368.996, 878.752, 375.146],
    [80, 682.915, 383.527, 869.715, 389.691],
    [84, 656.674, 391.404, 860.727, 396.995]
]

def ease(x):
    x=np.clip(x,0,1)
    return x*x*(3-2*x)

def source_image(path):
    src=oiio.ImageInput.open(str(path))
    if not src:raise OSError(str(path))
    try:return oiio.ImageSpec(src.spec()),src.read_image(format=oiio.HALF)
    finally:src.close()

def conform(frame,approved,revised,target):
    f=frame-1848
    t=ease((f-40)/8)*ease((84-f)/10)
    tmp=target.with_suffix('.edit.exr');tmp.unlink(missing_ok=True)
    if t==0:
        os.link(approved,tmp)
    else:
        marks=np.array(EYE_MARKS)
        l,r=np.array([np.interp(f,marks[:,0],c) for c in marks[:,1:].T]).reshape(2,2)
        rx,ry=r-l;scale=120/np.dot(r-l,r-l)
        spec,plate=source_image(approved);_,hair=source_image(revised)
        x=np.arange(spec.width,dtype='f')*(1680/spec.width)-l[0]
        y=np.arange(spec.height,dtype='f')[:,None]*(704/spec.height)-l[1]
        xx=340+(x*rx+y*ry)*scale;yy=143+(-x*ry+y*rx)*scale
        mask=(t*ease((xx-34)/56)*ease((330-xx)/41)*ease((yy-159)/76)).astype('f')
        rows,cols=np.where(mask>0)
        region=np.s_[rows.min():rows.max()+1,cols.min():cols.max()+1]
        orig=plate[region].astype('f')
        plate[region]=orig+(hair[region].astype('f')-orig)*mask[region][...,None]
        dest=oiio.ImageOutput.create(str(tmp))
        assert dest and dest.open(str(tmp),spec),tmp
        try:assert dest.write_image(plate),tmp
        finally:dest.close()
    os.replace(tmp,target)
