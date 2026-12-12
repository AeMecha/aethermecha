"""Bake the exact above-water luminous strands into height slices for moving reflections."""
from pathlib import Path
import json
import numpy as np
from scipy.ndimage import gaussian_filter, maximum_filter
from PIL import Image
from pond_layout import WATER_Z

source = Path(__file__).resolve().parents[1] / 'Source'
coverage = np.zeros((32,256,256),dtype=np.float32)
for strand in json.loads((source/'pond_glow.json').read_text()):
    line = np.array(strand)
    for a,b in zip(line,line[1:]):
        for p in np.linspace(a,b,max(2,int(np.linalg.norm(b[:3]-a[:3])/.55)+1)):
            if p[2]<WATER_Z: continue
            u=(p[0]+420.)/960.*255
            v=(p[1]+775.)/565.*255
            w=(p[2]-WATER_Z)/4.5-.5
            width=max(.7,p[3]/2.7)
            for wi in range(max(0,int(np.floor(w-1))),min(32,int(np.ceil(w+1))+1)):
                i,j=int(u),int(v)
                xx,yy=np.meshgrid(np.arange(i-2,i+3),np.arange(j-2,j+3))
                ink=np.exp(-((xx-u)**2+(yy-v)**2)/(2*width**2)-.9*(wi-w)**2)
                tile=coverage[wi,j-2:j+3,i-2:i+3]
                np.maximum(tile,ink,out=tile)
atlas = np.zeros((1024,2048,3),np.uint8)
for i,core in enumerate(coverage):
    soft=gaussian_filter(core,1.9)
    bloom=gaussian_filter(maximum_filter(core,5),6.)
    layer=np.stack([core,np.minimum(soft*2,1),np.minimum(bloom*1.6,1)],axis=-1)
    y=(i//8)*256
    x=(i%8)*256
    atlas[y:y+256,x:x+256]=(np.clip(layer,0,1)*255).astype('uint8')
Image.fromarray(atlas).save(source/'Woodland/PondReflections.png')
