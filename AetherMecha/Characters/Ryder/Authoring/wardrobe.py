"""Dye the service shell and bake Ryder's short brown beard, crop and workshop insignia."""
from pathlib import Path
import json, shutil
import numpy as np
from PIL import Image,ImageDraw
root=Path(__file__).resolve().parents[1];dst=root/'Textures';src=root.parent/'Chuck/Textures'
spec=json.loads((src/'Materials.json').read_text())
for f in src.glob('*.png'):
    key=f.stem
    if key in ('CropFiber','BeardFiber','Face','Body','Iris','Shell','Lapel','Shirt','Undershirt','TrouserWeave'):
        im=Image.open(f).convert('RGBA');v=np.array(im).astype(float);rgb=v[:,:,:3];lum=rgb.mean(2)
        if key in ('CropFiber','BeardFiber'):
            rgb[:]=np.array([48,33,29] if key=='CropFiber' else [47,30,26])+((lum-(99 if key=='CropFiber' else 63))*.58)[:,:,None]
        elif key in ('Face','Body'):
            # The grey undercoat and dark hairs are recorded on both sides of the VRoid UV seam.
            sat=(rgb.max(2)-rgb.min(2));hair=np.clip((49-sat)/31,0,1)*np.clip((151-lum)/42,0,1)
            skin=rgb*[1.09,1.055,1.02]+[6,2,-2]
            dark=np.array([48,31,24])+(lum-80)[:,:,None]*.45
            rgb[:]=skin*(1-hair[:,:,None])+dark*hair[:,:,None]
        elif key=='Iris':rgb[:]=np.stack([lum*.9+22,lum*.60+13,lum*.29+7],2)
        else:
            base={'Shell':(44,43,48),'Shirt':(29,27,29),'Undershirt':(36,34,36),'Lapel':(34,33,36),'TrouserWeave':(46,44,46)}[key]
            rgb[:]=np.array(base)+(lum-np.median(lum))[:,:,None]*.88
        Image.fromarray(v.clip(0,255).astype('uint8')).save(dst/f.name)
    else:shutil.copyfile(f,dst/f.name)
rng=np.random.default_rng(817);yy,xx=np.indices((256,256))
for key,tint,rough,metal in [('Enamel',(202,86,25),.59,.04),('Frame',(27,24,25),.31,.40),('Lens',(168,86,26),.14,.04),('Tool',(153,145,134),.38,.66)]:
    grit=(rng.normal(0,1.7,(256,256))+1.8*np.sin(xx*np.pi/2)*np.cos(yy*np.pi/3))[:,:,None]
    Image.fromarray(np.uint8(np.clip(np.array(tint)+grit,0,255))).save(dst/(key+'.png'))
    spec[key]=dict(texture=key,rough=rough,metal=metal,spec=.42,alpha=False,normal=None,em=None,color=[1.,1.,1.])
# A worn enamel gear and two crossed spanners on a woven graphite field.
N=512;im=Image.new('RGB',(N,N),(45,43,46));dr=ImageDraw.Draw(im)
from math import sin,cos,pi
pts=[]
for i in range(12):
    for dt,rad in [(-.48,126),(-.28,126),(-.24,149),(.23,149),(.28,126)]:
        a=(i+dt)*pi/6;pts.append((256+rad*cos(a),256+rad*sin(a)))
dr.polygon(pts,fill=(111,106,100));dr.ellipse((160,160,352,352),fill=(46,44,47))
for flip in (1,-1):
    icon=Image.new('RGBA',(512,512));d=ImageDraw.Draw(icon)
    d.rounded_rectangle((243,136,269,438),13,fill=(191,182,167));d.ellipse((226,76,286,166),fill=(191,182,167));d.polygon([(242,70),(272,70),(269,116),(257,130),(244,116)],fill=(0,0,0,0));d.ellipse((251,410,261,420),fill=(64,60,60))
    icon=icon.rotate(44*flip,Image.Resampling.BICUBIC);im.paste(icon,mask=icon.getchannel('A'))
dr.rounded_rectangle((18,18,494,494),28,outline=(158,73,33),width=7)
im.save(dst/'Insignia.png');spec['Insignia']=dict(spec['Enamel'],texture='Insignia',rough=.78,metal=0.)
spec['Lens']['opacity']=.34
(dst/'Materials.json').write_text(json.dumps(spec,indent=2)+'\n')
# A visible fine scalp grain through the taper keeps the sides from reading as a solid cap.
from PIL import ImageFilter
res=1024;root_rng=np.random.default_rng(416)
u,v=np.meshgrid(np.arange(res)/res,np.arange(res)[::-1]/res)
fade=np.clip((v-.56)/.44,0.,1.)**1.7
fleck=root_rng.normal(0,4.0,(res,res,1))
warm=np.array([51.,36.,30.])+(np.array([94.,65.,52.])-np.array([51.,36.,30.]))*fade[:,:,None]
im=Image.fromarray(np.uint8(np.clip(warm+fleck,0,255)));pen=ImageDraw.Draw(im)
for i in range(83500):
    x,y=root_rng.integers(0,res,2);v=1-y/res;theta=x/res*np.pi*2
    if v>.67 and root_rng.random()<((v-.67)/.33)*.42:continue
    dx=float((.8+1.7*np.sin(theta))*root_rng.uniform(.6,1.5));dy=float(root_rng.uniform(1,4)*(1-.46*v));value=int(root_rng.uniform(27,64)+max(0,v-.65)*33)
    pen.line((x,y,x+dx,y+dy),fill=(value+8,value-2,value-7),width=1)
im.save(dst/'Fade.png')
spec['Fade']=dict(spec['CropFiber'],texture='Fade',rough=.81,metal=0.,normal=None)
(dst/'Materials.json').write_text(json.dumps(spec,indent=2)+'\n')
from hairline import bake
bake(dst)
