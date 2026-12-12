"""Register the VRoid's original lashes, brow and white iris to the surviving half-face."""
import numpy as np
from relief_refuge_vrm import Model, xyz
from relief_revenant_face import local_face
from relief_revenant_pose import HEAD

def skull_profile(v):
    x,y,z=v.T.copy()
    lower=np.clip((6.-z)/8.,0.,1.)
    v[:,0]*=1.-.105*lower
    v[:,2]+=.38*lower-.12*np.exp(-((z-5.)/2.5)**2)
    # Flatten the nasal bone under the living bridge, soften the brow and
    # taper the mandible; keep the open side's orbital aperture legible.
    nasal=np.exp(-(x/1.55)**4-((z-4.1)/3.1)**4)
    brow=np.exp(-((z-8.6)/1.8)**2)*np.exp(-(x/5.6)**4)
    living=np.clip((1.1-x)/2.3,0.,1.)
    near=np.exp(-((abs(x)-3.45)/2.5)**4-((z-6.6)/2.18)**4)
    front=np.clip((y-3.3)/3.8,0,1)
    v[:,1]-=front*(1.06*nasal+.57*brow+1.25*near*living)
    v[:,2]+=front*(.27+.40*living)*np.exp(-((abs(x)-3.1)/2.7)**4-((z-3.6)/1.9)**2)
    return v

def eyes():
    model=Model('Sample2');parts={}
    kinds={1:'Sclera',2:'Liner',3:'Liner',4:'Liner',5:'MilkIris',6:'Catchlight'}
    for prim in model.g['meshes'][0]['primitives']:
        slot=prim['material']
        if slot not in kinds:continue
        attr=prim['attributes'];raw=xyz(model.acc(attr['POSITION']))*100
        tris=model.acc(prim['indices']).astype(int).reshape(-1,3)
        tris=tris[(raw[tris,0]<0).all(1)]
        if not len(tris):continue
        ids,ff=np.unique(tris,return_inverse=True)
        v=local_face(raw[ids]);v[:,1]+={1:.065,2:.076,3:.09,4:.10,5:.10,6:.13}[slot]
        uv=model.acc(attr['TEXCOORD_0'])[ids].copy()
        uv[:,1]=1.-uv[:,1]
        if slot in (2,3,4):uv[:,1]=(uv[:,1]+4-slot)/3.
        chunks=parts.setdefault(kinds[slot],[])
        chunks.append((v+HEAD,ff.reshape(-1,3)[:,::-1],uv))
    result={}
    for label,chunks in parts.items():
        vs=[];faces=[];uv=[];n=0
        for v,ff,st in chunks:vs.append(v);faces.append(ff+n);uv.append(st);n+=len(v)
        result[label]=(np.concatenate(vs),np.concatenate(faces),np.concatenate(uv))
    return result

