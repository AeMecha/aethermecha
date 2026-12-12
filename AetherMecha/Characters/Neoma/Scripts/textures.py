"""Derive Neoma's UV maps from the clean CC0 avatar and author woven material tiles."""
from pathlib import Path
from PIL import Image
import io,struct,json,numpy as np
root=Path(__file__).resolve().parents[1]
d=root/'Textures'
raw=(root.parent/'Lhaeira/Base/HairSample_Female.vrm').read_bytes()
size=struct.unpack_from('<I',raw,12)[0]
g=json.loads(raw[20:20+size]); buf=raw[28+size:]
def write(label,arr):
 Image.fromarray(np.clip(arr,0,255).astype('uint8')).save(d/(label+'.png'))
for label,i in [('Face',11),('Body',15),('Mouth',0),('Sclera',4),('Brows',8),('Lashes',7),('Eyeliner',5),('Iris',9),('EyeLight',10),('EyeExtra',14)]:
 v=g['bufferViews'][g['images'][i]['bufferView']]
 offset=v.get('byteOffset',0)
 a=np.array(Image.open(io.BytesIO(buf[offset:offset+v['byteLength']])).convert('RGBA')).astype(float)
 rgb=a[:,:,:3]; lum=rgb.max(2)/255
 if label=='Iris':
  rgb[:]=np.stack((15+62*lum**1.6,28+132*lum**1.4,44+171*lum**1.15),-1)
  # Add a legible pupil and restrained radial fibres inside the base iris UV islands.
  iy,ix=np.mgrid[:a.shape[0],:a.shape[1]]
  dx=((ix/a.shape[1]+.25)% .50-.25)
  dx=np.where(ix/a.shape[1]<.5,ix/a.shape[1]-.25,ix/a.shape[1]-.75)/.111
  dy=(iy/a.shape[0]-.246)/.123
  r=np.sqrt(dx*dx+dy*dy); phi=np.arctan2(dy,dx)
  fiber=(3*np.sin(phi*47+r*4)+2.5*np.cos(phi*79-r*7))*np.exp(-((r-.68)/.24)**2)
  rgb[:]+=fiber[:,:,None]*[.45,1,1.15]
  pupil=np.clip((.43-r)/.105,0,1)[:,:,None]
  rgb[:]=rgb*(1-.78*pupil)+np.array([13,25,39])*.78*pupil
 elif label=='EyeLight':
  rgb[:]=[237,247,254]; a[:,:,3]*=.70
 elif label in ['Lashes','Eyeliner','Brows']:
  col=(116,82,52) if label=='Brows' else (50,37,34)
  rgb[:]=np.array(col)[None,None,:]+lum[:,:,None]*18
 elif label in ['Body','Face']:
  if label=='Body':
   cool=np.clip((rgb[:,:,2]-rgb[:,:,0]+9)/24,0,1)[:,:,None]
   rgb[:]=rgb*(1-cool)+np.array([239,204,192])*cool
  rgb[:]=rgb*[.984,.967,.946]+[4,4,7]
  if label=='Face':
   iy,ix=np.mgrid[:a.shape[0],:a.shape[1]]; u=ix/a.shape[1]; v=iy/a.shape[0]
   lip=np.exp(-((u-.5)/.034)**4-((v-.753)/.009)**2)[:,:,None]
   rgb[:]=rgb*(1-lip*.29)+np.array([212,135,132])*.29*lip
 write(label,a)
rng=np.random.default_rng(55)
y,x=np.mgrid[0:512,0:512]/512
for name,lo,hi in [('Hair',[153,111,67],[238,199,135]),('Champagne',[162,119,74],[247,213,151])]:
 t=.52+.21*np.cos(2*np.pi*(x*3+.13*np.sin(y*6)))+.11*np.sin(2*np.pi*(x*13+.19*np.sin(y*7)))+.08*np.sin(2*np.pi*(x*38+.08*np.sin(y*12)))+.055*np.sin(2*np.pi*x*83)
 write(name,np.array(lo)+(np.array(hi)-lo)*t[:,:,None])
# A seamless repeat of chain stitches: the crossed loops cast their own small yarn shadows.
for name in ['Crochet','Linen']:
 if name=='Crochet':
  u=x*8; v=y*8
  tonal=np.zeros_like(x)
  for shift in [0,.5]:
   dx=(u+shift+.5)%1-.5; dy=(v+shift+.5)%1-.5
   r=np.sqrt((dx/.355)**2+(dy/.455)**2)
   tonal+=22*np.exp(-((r-.96)/.23)**2)-10*np.exp(-((r-.65)/.19)**2)
  c=215+tonal+2*np.sin(2*np.pi*(x*181+y*137))
 else:
  c=238+1.9*np.sin(2*np.pi*x*147)+1.55*np.sin(2*np.pi*y*150)+rng.normal(0,.8,x.shape)
 write(name,np.stack([c+2,c,c-3],-1))
