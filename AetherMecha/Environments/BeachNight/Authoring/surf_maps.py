"""Tileable bubble-cell film and torn foam coverage. R is lace, G is foam density, B is speckle."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.spatial import cKDTree
rng=np.random.default_rng(40558)
n=1024
y,x=np.mgrid[0:n,0:n]/n
def noise(scale):
    a=rng.normal(size=(scale,scale)); yy,xx=np.mgrid[0:n,0:n]*scale/n
    z=map_coordinates(a,[yy,xx],order=3,mode='grid-wrap');return (z-z.mean())/z.std()
wx=(x+.013*noise(9)+.0024*noise(31))%1
wy=(y+.019*noise(8)+.0022*noise(34))%1
coords=np.c_[wx.ravel(),wy.ravel()]
def lace(count,width):
    tree=cKDTree(rng.random((count,2)),boxsize=1);ds,_=tree.query(coords,k=2)
    return np.exp(-((ds[:,1]-ds[:,0])/width)**2).reshape(n,n)
l=lace(370,.0037);b=lace(2800,.0019)
extent=noise(13)+.39*noise(33)+.15*noise(80)
r=np.clip(.79*l+.5*b*np.clip(.5+.5*extent,0,1),0,1)
g=np.clip(.5+.37*extent+.10*noise(75),0,1)
fine=np.clip(.5+.21*noise(80)+.12*noise(190),0,1)
Image.fromarray((255*np.stack([r,g,fine],axis=-1)).astype('uint8')).save(Path(__file__).resolve().parents[1]/'Source/T_SwashLace.png')
