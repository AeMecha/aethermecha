"""Carry the approved subpixel hair corrections into the matched low-light forest plates."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import os
import sys
import cv2
import numpy as np
import OpenImageIO as oiio
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Grooms/ForestDrift'))
from finish_shoulder import source_image

root=Path('/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/KilnFoundry')
approved=root.parent/'EX47E_TiltServos'/'Master'
out=root/'Forest'
out.mkdir(exist_ok=True)
oiio.attribute('threads',2)
cv2.setNumThreads(1)
def luminance(image):
    small=cv2.resize(image[:,:,:3].astype('f'),(240,101),interpolation=cv2.INTER_AREA)
    return cv2.GaussianBlur(small @ np.array([.2126,.7152,.0722],'f'),(9,9),0)
def process(index):
    name=f'{index:06}.exr'
    spec,night=source_image(root/'ForestDark'/name)
    _,day=source_image(root/'ForestNeutral'/name)
    _,original=source_image(approved/name)
    gain=np.clip((luminance(night)+.0001)/(luminance(day)+.0001),.05,1.05)
    gain=cv2.resize(gain,(spec.width,spec.height),interpolation=cv2.INTER_LINEAR)
    for channel in range(3):
        residual=original[:,:,channel].astype('f')-day[:,:,channel].astype('f')
        night[:,:,channel]=np.maximum(0.,night[:,:,channel].astype('f')+residual*gain)
    tmp=out/(name+'.partial.exr')
    dest=oiio.ImageOutput.create(str(tmp))
    assert dest.open(str(tmp),spec) and dest.write_image(night)
    assert dest.close()
    os.replace(tmp,out/name)
if __name__=='__main__':
    with ThreadPoolExecutor(3) as pool:list(pool.map(process,range(1848,1944)))
