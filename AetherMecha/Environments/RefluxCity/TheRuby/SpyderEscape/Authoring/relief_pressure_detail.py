"""Periodic fine-scale density and curl for native sub-voxel shading."""
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter
from PIL import Image
rng=np.random.default_rng(81181);rgb=[]
for widths in ((5.2,2.3,1.05),(3.8,1.8,.85),(4.6,2.1,1.1)):
 field=0
 for k,sigma in enumerate(widths):
  n=gaussian_filter(rng.standard_normal((128,128,128),dtype=np.float32),sigma,mode='wrap');field=field+(.54,.28,.18)[k]*n/n.std()
 rgb.append(np.clip(.5+field*.27,0,1))
v=np.rint(np.stack(rgb,-1)*255).astype('uint8');sheet=v.reshape(8,16,128,128,3).transpose(0,2,1,3,4).reshape(1024,2048,3)
Image.fromarray(sheet).save(Path(__file__).resolve().parents[1]/'Source/Relief/T_LockNine_Turbulence.png')
