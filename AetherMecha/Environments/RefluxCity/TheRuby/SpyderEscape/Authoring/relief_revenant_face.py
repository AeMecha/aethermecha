"""Fit the project's VRoid face, its own lids and painted skin to the remaining facial bones."""
import numpy as np
from relief_refuge_vrm import Model, xyz
from relief_revenant_pose import HEAD

def local_face(v):
    x,y,z=v.T
    # Keep the VRoid temple, eyelid aperture and small nose in one coordinate space.
    # The forehead rolls back under the existing silver hairline.
    h=z-124.48
    setback=np.clip((h-3.)/8.,0.,1.)
    setback=setback**2*(3.-2.*setback)
    # Pull the crown beneath the silver forelock without flattening the cheek or nose.
    brow=np.clip((h-1.8)/5.2,0.,1.)
    depth=2.57+.985*y-4.15*setback-.34*brow
    return np.column_stack((x*(.837+.033*np.clip(h/8.,0,1)),depth,6.65+.90*h-.83*setback))

def margin(v):
    x,y,z=np.asarray(v).T
    # Trace the break from the hair part, past the empty orbit and across the
    # upper lip. Leave a narrow amount of the living cheek below the eye.
    seam=np.interp(z,[116.,118.,119.4,120.25,121.25,123.,125.3,127.3,130.5,137.8],
                    [-6.8,-5.35,-3.65,-1.28,.80,1.14,.82,1.44,1.95,1.25])
    return np.minimum(np.minimum(seam+.37*np.sin(z*2.0+.45*y)+.15*np.sin(z*4.9+y*.20)-x, y+.25),z-117.4)

def face():
    model=Model('Sample2')
    points=[];tex=[];faces=[];lookup={}
    for prim in model.g['meshes'][0]['primitives']:
        if prim['material']!=7:continue
        v=xyz(model.acc(prim['attributes']['POSITION']))*100
        uv=model.acc(prim['attributes']['TEXCOORD_0']).copy();uv[:,1]=1.-uv[:,1]
        for ids in model.acc(prim['indices']).reshape(-1,3):
            polygon=[]
            for a,b in zip(ids,np.roll(ids,-1)):
                lhs,rhs=margin(v[a]),margin(v[b])
                if lhs>=0:polygon.append((v[a],uv[a]))
                if (lhs>=0)!=(rhs>=0):
                    w=lhs/(lhs-rhs);polygon.append((v[a]+w*(v[b]-v[a]),uv[a]+w*(uv[b]-uv[a])))
            if len(polygon)<3:continue
            idx=[]
            for pt,st in polygon:
                key=tuple(np.round(np.r_[pt,st],5))
                if key not in lookup:
                    lookup[key]=len(points);points.append(pt);tex.append(st)
                idx.append(lookup[key])
            for j in range(1,len(idx)-1):faces.append((idx[0],idx[j+1],idx[j]))
    return local_face(np.array(points))+HEAD,faces,np.array(tex)

