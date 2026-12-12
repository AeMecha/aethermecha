"""Use the embedded adult VRM's authored facial features for the surviving side of the portrait."""
from pathlib import Path
from io import BytesIO
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from scipy.ndimage import gaussian_filter
from relief_refuge_vrm import Model
m=Model('Sample3');tile=1024;atlas=Image.new('RGBA',(4*tile,2*tile));rng=np.random.default_rng(97)
for i in range(8):
    im=Image.open(BytesIO(m.image(i))).convert('RGBA').resize((tile,tile),Image.Resampling.LANCZOS)
    data=np.asarray(im).copy();rgb=data[:,:,:3].astype(float);lum=rgb@[.25,.57,.18]
    if i==7:
        # Clean the original neon cheek transfer while preserving painted lip, nose and eyelid values.
        y,x=np.indices(lum.shape);chroma=(rgb[:,:,2]>rgb[:,:,0]*.93)&(y>tile*.47)&((x<tile*.32)|(x>tile*.68))
        base=gaussian_filter(np.where(chroma,222.,lum),1.2)
        tone=np.clip((base-105.)/125.,0,1)[:,:,None]
        rgb=np.array([85.,59.,71.])+tone*[119,132,126]
        vermilion=np.clip((data[:,:,0].astype(float)-data[:,:,1])/63.,0,1)*np.exp(-((x-tile*.50)/(.10*tile))**2-((y-.72*tile)/(.21*tile))**2)
        rgb+=vermilion[:,:,None]*[10,-9,-5]
        # Subcutaneous shadow, branching fractures and a few tiny freckles. Both
        # eye islands stay clear so the intact lid and iris retain their contrast.
        fracture=Image.new('L',(tile,tile));ink=ImageDraw.Draw(fracture)
        for x0,y0,steps in [(.46,.10,68),(.57,.17,68),(.40,.28,52),(.67,.25,65),(.46,.58,45),(.54,.65,51)]:
            pos=np.array([x0,y0])*tile;path=[tuple(pos)];heading=rng.uniform(.9,1.7)
            for j in range(steps):
                heading=np.clip(heading+rng.normal(0,.22),.40,2.4)
                pos=pos+np.array([np.cos(heading),np.sin(heading)])*rng.uniform(1.6,3.9)
                path.append(tuple(pos))
                if j in (13,31,45):
                    fork=[tuple(pos)];p2=pos.copy()
                    for k in range(13):
                        p2=p2+[rng.uniform(-3.8,-.4),rng.uniform(.7,2.4)];fork.append(tuple(p2))
                    ink.line(fork,fill=118,width=1)
            ink.line(path,fill=190,width=2)
        fiss=np.asarray(fracture.filter(ImageFilter.GaussianBlur(.44)))/255.
        wash=np.asarray(fracture.filter(ImageFilter.GaussianBlur(4.6)))/255.
        rgb-=fiss[:,:,None]*[78,72,72]+wash[:,:,None]*[46,39,36]
        grain=rng.normal(0,1.,lum.shape);rgb+=grain[:,:,None]*1.55
    elif i==5:
        v=np.clip(lum/185.,0,1)[:,:,None];rgb=np.array([16,22,25])+v*[140,154,150]
    elif i in (2,3,4):
        rgb=np.zeros_like(rgb)+([61,48,48] if i==4 else [40,34,39])
    elif i==1:rgb=155+(lum[:,:,None]-180)*.35+np.array([7,2,2])
    elif i==0:rgb=rgb*.52+[16,7,10]
    data[:,:,:3]=rgb.clip(0,255).astype('uint8')
    inner=Image.fromarray(data).resize((1004,1004),Image.Resampling.LANCZOS);patch=np.pad(np.asarray(inner),((10,10),(10,10),(0,0)),mode='edge')
    atlas.paste(Image.fromarray(patch),((i%4)*tile,(i//4)*tile))
atlas.save(Path(__file__).resolve().parents[1]/'Source/Relief/T_Pale_Portrait.png')

