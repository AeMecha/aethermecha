from pathlib import Path
import subprocess,sys,tempfile
import numpy as np,json
out=Path(__file__).resolve().parents[2]/"Source/AzureGate"
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
def read(name):
 j=json.load(open(out/(name+'_locks.json')));p=np.array(j['v']);f=np.array(j['faces']);uv=np.array(j['uv']);m=np.array(j['m']);sm=uv.mean(1);sl=j['slots'];v=sm[:,1];u=sm[:,0]
 mask=(m==sl.index('Anime portrait'))&(u>.50)&(v<.5) if name!='Commuter' else (m==sl.index('Portrait'))&(((u>.75)&(v<.5))|((u>.50)&(u<.75)&(v>.75)))
 tris=p[f[mask]];uv=uv[mask]
 xyz=np.concatenate([tris,uv],axis=2).reshape(-1,5)
 _,ids=np.unique(xyz.round(4),return_inverse=True,axis=0);face=ids.reshape(-1,3);edges=face[:,[0,1,1,2,2,0]].reshape(-1,2)
 _,labels=connected_components(coo_matrix((np.ones(len(edges)),(edges[:,0],edges[:,1])),shape=(ids.max()+1,)*2),directed=False)
 return tris,uv,labels[face[:,0]]
def surface_grid(xyz,tex):
    # Cross-sections through the original hair UVs preserve each individual fringe and part.
    edge=xyz[:,[0,1,1,2,2,0]].reshape(-1,2,3);uv=tex[:,[0,1,1,2,2,0]].reshape(-1,2,2)
    lo,hi=uv[:,:,1].min(),uv[:,:,1].max()
    if hi-lo<.004:return None
    rows=[]
    for v in np.linspace(lo+.00012,hi-.00012,32):
        ok=(uv[:,0,1]-v)*(uv[:,1,1]-v)<=0
        ok&=np.abs(uv[:,1,1]-uv[:,0,1])>.000001
        ee=edge[ok];u=uv[ok]
        if len(ee)<2:return None
        t=(v-u[:,0,1])/(u[:,1,1]-u[:,0,1])
        col=u[:,0,0]+t*(u[:,1,0]-u[:,0,0]);pts=ee[:,0]+t[:,None]*(ee[:,1]-ee[:,0])
        sort=np.argsort(col);col=col[sort];pts=pts[sort]
        at=np.linspace(col[0],col[-1],13)
        rows.append(np.stack([np.interp(at,col,pts[:,j]) for j in range(3)],axis=-1))
    grid=np.array(rows)
    if grid[0,:,2].mean()<grid[-1,:,2].mean():grid=grid[::-1]
    length=np.linalg.norm(np.diff(grid[:,6],axis=0),axis=1).sum()
    if length<2.4 or np.max(np.linalg.norm(np.diff(grid,axis=0),axis=2))>7.:return None
    return grid
for k,name in enumerate(('Harlan','Ivo','Tomas','Commuter')):
    rng=np.random.default_rng(619+k);xyz,uv,ids=read(name);grids=[]
    for idx in np.unique(ids):
        if (ids==idx).sum()<10:continue
        grid=surface_grid(xyz[ids==idx],uv[ids==idx])
        if grid is not None:grids.append(grid)
    weights=np.array([np.linalg.norm(g[:,12]-g[:,0],axis=1).mean()**.78 for g in grids])
    total=6800 if name in ('Tomas','Commuter') else 4700
    counts=np.ceil(total*weights/weights.sum()).astype(int)
    points=[];width=[];p=np.linspace(0,1,22)[None,:]
    for g,n in zip(grids,counts):
        lane=(np.arange(n)[:,None]+rng.random((n,1)))/n
        t=np.clip(rng.uniform(.008,.07,(n,1))+p*rng.uniform(.76,.995,(n,1)),0,1)
        v=31*t;i=np.minimum(30,v.astype(int));dv=(v-i)[:,:,None]
        u=12*np.clip(lane+.028*np.sin(p*np.pi*2+lane*4)*np.sin(p*np.pi),0,1)
        j=np.minimum(11,u.astype(int));du=(u-j)[:,:,None]
        pts=(g[i,j]*(1.-du)+g[i,j+1]*du)*(1.-dv)+(g[i+1,j]*(1.-du)+g[i+1,j+1]*du)*dv
        center=np.array([0.,1.,158.5 if name=='Commuter' else 170.])
        normal=pts-center;normal[:,:,2]=np.maximum(.4,normal[:,:,2])
        normal/=np.maximum(.001,np.linalg.norm(normal,axis=2,keepdims=True))
        fly=rng.random((n,1))<.07
        lift=.09+rng.uniform(.02,.10,(n,1))+.09*np.sin(p*np.pi)+fly*.44*p**1.8
        pts+=normal*lift[:,:,None]
        points.append(pts);width.append(rng.uniform(.021,.039,(n,1))*(1.-.92*p**2.1))
    points=np.concatenate(points).astype('<f4');width=np.concatenate(width).astype('<f4')
    assert len(grids)>18 and len(points)>=total,(name,len(grids),len(points))
    with tempfile.NamedTemporaryFile() as f:
        np.array(points.shape[:2],'<i4').tofile(f);points.tofile(f);width.tofile(f);f.flush()
        subprocess.run([sys.argv[1],f.name,str(out/('GR_'+name+'_Locks.abc'))],check=True)
    print(name,len(grids),len(points))
