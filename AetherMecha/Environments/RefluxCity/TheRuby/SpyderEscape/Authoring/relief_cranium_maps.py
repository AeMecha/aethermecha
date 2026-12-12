"""Tileable close-shot pore, fissure, soot and ridge maps for the repaired skull."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.spatial import cKDTree
d=Path(__file__).resolve().parents[1]/'Source/Relief';rng=np.random.default_rng(2504);size=1536
y,x=np.indices((size,size),dtype='f4')/size
def layer(k):
 p=rng.normal(0,1,(k,k)).astype('f4')
 return map_coordinates(p,[y*k,x*k],order=3,mode='grid-wrap').astype('f4')
b=layer(9);mid=layer(48);grain=layer(304);micro=rng.normal(0,1,(size,size)).astype('f4')
xy=np.stack([(x+.010*layer(14)+.0024*layer(65))%1,(y+.014*layer(11)+.0021*layer(58))%1],axis=-1)
ds=cKDTree(rng.random((74,2)),boxsize=1).query(xy,k=2,workers=6)[0]
gap=ds[:,:,1]-ds[:,:,0];vein=np.exp(-(gap/.0027)**2)*np.clip(.45+.50*b+.18*mid,0,1)
pit=np.clip((-grain-.72)*1.5,0,1);oxide=np.clip(.25-.35*b-.15*mid,0,.9);stain=np.clip(.17+.24*mid+.17*grain,0,.7)
rgb=(np.array([154,135,118],dtype='f4')+b[:,:,None]*[10,12,13]+mid[:,:,None]*[12,11,9]+grain[:,:,None]*4+micro[:,:,None]*2)
rgb*=1-oxide[:,:,None]*[.39,.31,.24]-vein[:,:,None]*[.61,.67,.67]-pit[:,:,None]*.18-stain[:,:,None]*.14
height=.55*mid+.14*grain+.02*micro-.72*vein-.23*pit
nx=np.roll(height,1,axis=1)-np.roll(height,-1,axis=1);ny=np.roll(height,1,axis=0)-np.roll(height,-1,axis=0);normal=np.stack([nx*1.6,ny*1.6,np.ones_like(nx)],-1);normal/=np.linalg.norm(normal,axis=-1,keepdims=True)
Image.fromarray(rgb.clip(0,255).astype('uint8')).save(d/'T_Rail_Cranium.png')
Image.fromarray(((normal*.5+.5)*255).astype('uint8')).save(d/'T_Rail_CraniumN.png')

