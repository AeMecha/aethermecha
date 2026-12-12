"""Dye the existing VRoid cloth/skin maps and bake the new longitudinal hair grain."""
from pathlib import Path
import json,shutil
import numpy as np
from PIL import Image
root=Path(__file__).resolve().parents[1];source=root.parent/'Chuck/Textures';out=root/'Textures';out.mkdir(exist_ok=True)
desc=json.loads((source/'Materials.json').read_text())
tones={'Shell':(81,48,33),'Lapel':(94,57,39),'Binding':(51,37,29),'Shirt':(31,29,30),'Undershirt':(38,34,33),
       'BeardFiber':(82,47,29),'Brow':(83,48,32),'Iris':(128,77,41),'TrouserWeave':(41,42,47),'BootHide':(35,32,32)}
for tex in set(v[k] for v in desc.values() for k in ('texture','normal') if v.get(k)):
    img=Image.open(source/(tex+'.png')).convert('RGBA')
    if tex in tones:
        p=np.array(img);lum=p[:,:,:3].astype(float)@np.array([.299,.587,.114]);z=(lum-np.median(lum))/(np.std(lum)+.1)
        light=np.clip(1+(.085 if tex in ('Shell','Lapel') else .19)*z,.50,1.65);p[:,:,:3]=np.clip(light[:,:,None]*tones[tex],0,255).astype('uint8')
        img=Image.fromarray(p)
    img.save(out/(tex+'.png'))
# Use an unshaved complexion. Tint the cheek shadow warm beneath the beard.
original=np.array(Image.open(source/'Face.png').convert('RGB'),float)
clean=np.array(Image.open(root.parent/'Jay/ReferenceEdition/Textures/FaceAdult.png').convert('RGB').resize((original.shape[1],original.shape[0])),float)
yy=np.indices(original.shape[:2])[0]/original.shape[0]
mask=np.clip((yy-.55)*16,0,1)*np.clip((clean[:,:,0]-original[:,:,0]-12)/60,0,1)
face=clean*(1-.54*mask[...,None])+np.array([85,49,34])*.54*mask[...,None]
Image.fromarray(np.uint8(face)).save(out/'Face.png')
# Retain the pupil, limbal rim and alpha exactly; recolour through linear ratios.
iris=np.array(Image.open(source/'Iris.png').convert('RGBA'));lum=iris[:,:,:3].astype(float)@np.array([.299,.587,.114])
iris[:,:,:3]=np.uint8(np.clip(lum[...,None]*[1.68,1.04,.65],0,255))
Image.fromarray(iris).save(out/'Iris.png')
for key,col in {'Chestnut':(69,38,26),'CopperLocks':(88,50,32),'DeepLocks':(44,29,22),'Beard':(78,46,28),'Whisker':(106,65,38)}.items():
    n=512;y,x=np.mgrid[:n,:n];wave=x+1.5*np.sin(2*np.pi*y/n+1.7*np.sin(2*np.pi*x/n))
    grain=1+.13*np.cos(2*np.pi*wave/16)+.06*np.cos(2*np.pi*wave/6.4)+.12*np.cos(2*np.pi*x/n)
    Image.fromarray(np.uint8(np.clip(grain[...,None]*col,0,255))).save(out/(key+'.png'))
    desc[key]={'color':[1.,1.,1.],'rough':.62,'metal':0.,'spec':.25,'alpha':False,'texture':key,'normal':None,'em':None}
desc['RootShadow']=desc['DeepLocks'].copy()
desc['Shell']['normal']=None
(out/'Materials.json').write_text(json.dumps(desc,indent=2))

