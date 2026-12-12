"""Tileable normal and finish maps for the Lock Nine ceramic shell and woven undersuit."""
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter
from PIL import Image,ImageDraw
out=Path(__file__).resolve().parents[1]/'Source/Relief'
n=2048;rng=np.random.default_rng(927);y,x=np.indices((n,n),dtype=np.float32)
def noise(s):
 a=gaussian_filter(rng.standard_normal((n,n)).astype('f4'),s,mode='wrap');return a/max(.001,a.std())
def store(name,height,grain,wear,roughness,depth):
 dx=(np.roll(height,-1,1)-np.roll(height,1,1))*.5*depth
 dy=(np.roll(height,-1,0)-np.roll(height,1,0))*.5*depth
 normal=np.stack((-dx,-dy,np.ones_like(dx)),2);normal/=np.linalg.norm(normal,axis=2)[:,:,None]
 for suffix,pix in [('N',normal*.5+.5),('Finish',np.stack((grain,wear,roughness),2))]:
  Image.fromarray(np.rint(np.clip(pix,0,1)*255).astype('uint8')).save(out/('T_WatchHD_'+name+suffix+'.png'),compress_level=3)
scratch=Image.new('L',(n,n));brush=ImageDraw.Draw(scratch)
for j in range(1150):
 a,b=rng.uniform(0,n,2);l=rng.uniform(4,35)**1.18;angle=rng.uniform(-.40,.33)+(1.7 if j%5==0 else 0);dx,dy=l*np.cos(angle),l*np.sin(angle)
 for sx in (-n,0,n):
  for sy in (-n,0,n):brush.line([(a+sx,b+sy),(a+dx+sx,b+dy+sy)],fill=int(rng.uniform(45,180)),width=1+(j%13==0))
sc=gaussian_filter(np.array(scratch,dtype='f4')/255,.60,mode='wrap');peel=noise(2.2);m=noise(16);pits=np.clip((-peel-1.65)*1.3,0,1);height=.043*noise(1.0)-.33*pits-.54*sc
store('Ceramic',height,.51+.07*m+.035*peel,.8*sc+.17*pits,.36+.046*m+.061*pits-.23*sc,1.6)
a=2*np.pi*(x+.50*np.sin(y*2*np.pi/64))/16;b=2*np.pi*(y+.46*np.sin(x*2*np.pi/32))/16
weft=(.5+.5*np.cos(a))**2;warp=(.5+.5*np.cos(b))**2
parity=np.cos(a*.5)*np.cos(b*.5)
cloth=np.where(parity>0,weft+.39*warp,warp+.39*weft)
store('Weave',cloth,.49+.16*cloth+.025*m,.085*cloth,.70+.085*(1-cloth)+.023*m,.74)
print('2048 RESCUE SURFACES READY')
