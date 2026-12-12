"""Periodic turbulence for advection of flame, soot and hot air."""
import numpy as np
from scipy.ndimage import gaussian_filter
from PIL import Image
from pathlib import Path
r=np.random.default_rng(3821);arr=[]
for sig in (14.,5.3,1.9):
 g=gaussian_filter(r.normal(size=(256,256)),sig,mode='wrap');arr.append(np.uint8(np.clip(.5+.175*g/g.std(),0,1)*255))
Image.fromarray(np.stack(arr,-1)).save(Path(__file__).resolve().parents[1]/'Source/EmberFlow.png')
