"""Bake regional response and fine relief in the unmodified face UVs."""
from pathlib import Path
import sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, distance_transform_edt
dst=Path('/mnt/MECHA/AetherMecha/Environments/RefluxCity/OpeningDream/Source/PortraitReview')
dst.mkdir(exist_ok=True)
N=1024
for subject in ('Jay','Lhaeira'):
    data=np.load(Path(sys.argv[1])/(subject+'.npz'))
    xyz=np.zeros((N,N,3),np.float32)
    valid=np.zeros((N,N),bool)
    for tri,uv in zip(data['xyz'],data['uv']):
        uv=uv.copy();uv[:,1]=1-uv[:,1];p=uv*N-.5
        lo=np.maximum(np.floor(p.min(0)).astype(int),0);hi=np.minimum(np.ceil(p.max(0)).astype(int),N-1)
        if np.any(lo>hi):continue
        a,b=p[1]-p[0],p[2]-p[0];det=a[0]*b[1]-a[1]*b[0]
        if abs(det)<1.e-5:continue
        yy,xx=np.mgrid[lo[1]:hi[1]+1,lo[0]:hi[0]+1]
        dx,dy=xx-p[0,0],yy-p[0,1]
        u=(dx*b[1]-dy*b[0])/det;v=(a[0]*dy-a[1]*dx)/det
        mask=(u>=-.001)&(v>=-.001)&(u+v<=1.001)
        xyz[yy[mask],xx[mask]]=tri[0]+u[mask,None]*(tri[1]-tri[0])+v[mask,None]*(tri[2]-tri[0])
        valid[yy[mask],xx[mask]]=True
    indices=distance_transform_edt(~valid,return_distances=False,return_indices=True)
    x,y,z=xyz[tuple(indices)].transpose(2,0,1)
    eye=1.605 if subject=='Jay' else 1.480
    nose=1.564 if subject=='Jay' else 1.447
    mouth=1.533 if subject=='Jay' else 1.422
    def region(cx,cz,rx,rz):return np.exp(-((abs(x)-cx)/rx)**2-((z-cz)/rz)**2)
    front=np.clip((-y-.018)/.038,0,1)
    nose_zone=region(0,nose,.018,.034)*front;lip=region(0,mouth,.021,.006)*front
    cheeks=region(.052,nose+.004,.035,.027)*front
    brow=region(.029,eye+.033,.049,.022)*front
    ears=np.clip((abs(x)-(.086 if subject=='Jay' else .089))/.029,0,1)
    rng=np.random.default_rng(401 if subject=='Jay' else 925)
    noise=rng.normal(0,1,(N,N));var=gaussian_filter(noise,3.7);var/=var.std()
    rough=.505-.121*nose_zone-.070*lip-.06*brow+.032*cheeks+.007*var
    sss=.62+.22*cheeks+.24*ears-.21*lip-.10*nose_zone
    warmth=np.clip(.48*cheeks+.92*ears+.15*nose_zone,0,1)
    packed=np.stack((rough,sss,warmth),axis=-1)
    Image.fromarray(np.uint8(packed.clip(0,1)*255+.5)).save(dst/('T_'+subject+'_SkinResponse.png'))
    # Distributed, shallow depressions embedded in two finer scales of skin relief.
    specks=(rng.random((N,N))<.058)*rng.uniform(.35,1,(N,N))
    height=-gaussian_filter(specks,.65)+.055*gaussian_filter(noise,.95)+.055*gaussian_filter(noise,2.3)
    gy,gx=np.gradient(height)
    strength=(.62+.28*nose_zone+.15*cheeks)*(1-.88*lip)
    normal=np.stack((-gx*strength,gy*strength,np.ones_like(gx)),axis=-1)
    normal/=np.linalg.norm(normal,axis=-1,keepdims=True)
    Image.fromarray(np.uint8((normal*.5+.5)*255+.5)).save(dst/('T_'+subject+'_SkinMicro_N.png'))
