"""LROC albedo on the surviving lithosphere, fractured along irregular faults."""
from geography import ROOT
import numpy as np, cv2
from PIL import Image
from scipy.ndimage import gaussian_filter
rng=np.random.default_rng(769)
size=2048
y,x=np.mgrid[:size,:size].astype('float32')
x=(x-size*.46)/(size*.325);y=(size*.52-y)/(size*.325)
# The largest piece retains the near-side maria. Smaller pieces separate along a shear plane.
best=np.full(x.shape,-1e3,np.float32);rgb=np.zeros((*x.shape,3),np.float32);alpha=np.zeros_like(x)
source=np.array(Image.open(ROOT/'Source/lroc_color_poles_4k.tif').convert('RGB'))
seeds=[(-.48,.06),(.47,.62),(.50,.03),(.32,-.64),(.95,-.13),(.91,.45),(.77,-.63)]
for idx,(sx,sy) in enumerate(seeds):
 dx,dy=[(0,0),(.14,.17),(.26,.005),(.14,-.12),(.48,-.04),(.48,.22),(.30,-.22)][idx]
 xx=x-dx;yy=y-dy;r=xx**2+yy**2;zz=np.sqrt(np.clip(1-r,0,1))
 wr=.036*np.sin(xx*14+yy*11)+.021*np.sin(yy*27-xx*18)+.009*np.sin(xx*77+yy*48)
 X=xx+wr;Y=yy+.023*np.sin(xx*17-yy*11)
 ds=np.stack([(X-s)**2+(Y-t)**2 for s,t in seeds]);ds[0]-=.40
 own=ds[idx].copy();ds[idx]=6
 margin=ds.min(0)-own
 face=(r<1)&(margin>.012)
 lon=np.arctan2(xx,zz)+.10;lat=np.arcsin(np.clip(yy,-1,1))
 al=cv2.remap(source,((lon/(2*np.pi)+.5)*(source.shape[1]-1)).astype('f'),((.5-lat/np.pi)*(source.shape[0]-1)).astype('f'),cv2.INTER_LINEAR).astype('f')/255
 light=np.clip(-.56*xx+.59*yy+.55*zz,.0,1)
 col=np.clip((al-np.array([.56,.56,.55]))*1.48+.59,.09,1.)*(.14+.91*light[:,:,None]**.85)*np.array([.81,.83,1.])
 rim=np.exp(-np.maximum(margin-.012,0)/.017)*(.4+.6*light)
 col+=rim[:,:,None]*np.array([.31,.55,.81])
 take=face&(zz>best);rgb[take]=col[take];alpha[take]=1;best[take]=zz[take]
# Tiny pieces lift away from the fault in an interrupted orbit.
for i in range(108):
 a=rng.uniform(-1.18,1.05);d=rng.uniform(.97,1.64);xx=(np.cos(a)*d);yy=np.sin(a)*d
 cx=int(size*.46+xx*size*.325);cy=int(size*.52-yy*size*.325)
 radius=rng.uniform(1.3,5.5)*(1.65-d+.35)
 pts=np.array([(cx+radius*v*np.cos(k),cy+radius*.64*v*np.sin(k)) for k,v in zip(np.linspace(0,2*np.pi,8)[:-1],rng.uniform(.64,1.4,7))],np.int32)
 cv2.fillConvexPoly(rgb,pts,(.36,.41,.56),lineType=cv2.LINE_AA);cv2.fillConvexPoly(alpha,pts,1)
encoded=np.dstack((np.clip(rgb,0,1),alpha));Image.fromarray((encoded*255).astype('uint8')).save(ROOT/'Source/T_FracturedSatellite.png')
