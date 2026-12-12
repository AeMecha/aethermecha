"""Concrete loosens along two ceiling seams above the impact and falls through the light."""
from pathlib import Path
from mathutils import Euler
import numpy as np
import math
import bpy
here=Path(__file__).resolve().parent
exec((here/'pursuit_caches.py').read_text().split('def unit(v)')[0])
src=here.parent/'Source/Relief'
rng=np.random.default_rng(23731)
frames=[[] for _ in range(39)]
faces=[]
unit=np.array([[-1,-.5,.1],[.7,-.85,.08],[.9,.82,0],[-.65,.86,-.1],[.12,-.11,.8],[-.21,.13,-.65]])
for j in range(184):
    seam=j%3
    # The underside of the service ledge and the higher roof settle in succession.
    origin=np.array([(50,-30,-89)[seam]+rng.normal(0,12),(-43,23,26)[seam]+rng.uniform(-76,73),
                     (179,226,283)[seam]+rng.uniform(-11,16)])
    release=rng.uniform(.015,.18)+.035*seam
    drift=rng.normal(0,[13,11,12])+[0,0,-24]
    scale=rng.lognormal(-.31,.58,3).clip(.25,2.55)
    angular=rng.normal(0,5,3)
    for f,frame in enumerate(frames):
        dt=max(0,f/24-release)
        z=origin[2]+drift[2]*dt-490*dt*dt
        centre=origin+dt*drift
        centre[2]=max(.4,z)
        visible=np.clip(dt*40,0,1)*np.clip((z+4)/6,0,1)
        rot=np.array(Euler(angular*dt).to_matrix())
        frame.append((unit*scale*visible)@rot.T+centre)
    faces.extend(tuple(i+j*6 for i in f) for f in [(0,1,4),(1,2,4),(2,3,4),(3,0,4),(1,0,5),(2,1,5),(3,2,5),(0,3,5)])
abc('GC_LockNine_CeilingSediment',[np.concatenate(frame) for frame in frames],faces)
print('CEILING EXPORT OK')

