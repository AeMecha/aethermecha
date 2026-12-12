"""A strand-direction albedo for Neoma's editable half-up cards, with softer clump contrast."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter1d
dst=Path(__file__).resolve().parents[1]/'Source'
rng=np.random.default_rng(412)
n=1024
v,u=np.mgrid[:n,:n]/n
for name,base in [('Flax',(186,148,100)),('Champagne',(196,159,111))]:
    palette=np.zeros((n,n))
    for smooth,weight,warp in [(1.25,.046,.00095),(4.4,.033,.0015),(19.,.036,.0055),(75.,.015,.007)]:
        signal=gaussian_filter1d(rng.normal(size=n),smooth,mode='wrap')
        signal=(signal-signal.mean())/signal.std()
        track=u+warp*(np.sin(2*np.pi*v+2*np.sin(2*np.pi*u))+.34*np.sin(4*np.pi*v+1.6))
        x=(track*n)%n;i=x.astype(int);f=x-i
        palette+=weight*((1-f)*signal[i]+f*signal[(i+1)%n])
    color=np.array(base)*(1+palette[:,:,None]*np.array([.83,.99,1.12]))
    Image.fromarray(np.rint(np.clip(color,0,255)).astype('uint8')).save(dst/f'T_Portrait{name}.png')
