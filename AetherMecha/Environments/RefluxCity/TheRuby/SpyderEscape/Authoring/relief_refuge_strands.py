"""Comb the two head doubles on their authored UV islands and bake wind in head space."""
import sys,subprocess,tempfile
from pathlib import Path
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as R
from relief_survivor_motion import rig,make,data,fk

dest=Path(__file__).resolve().parents[1]/'Source/Relief'
def guides(d):
    f=d['faces'];tri=d['v'][f];uv=d['uv'];mat=d['mat']
    active=mat!=12
    tri,uv,mat=tri[active],uv[active],mat[active]
    records=np.concatenate((tri,uv,np.broadcast_to(mat[:,None,None],(*mat.shape,3,1))),2)
    _,ix=np.unique(records.reshape(-1,6).round(4),axis=0,return_inverse=True)
    ids=ix.reshape(-1,3);edges=ids[:,[0,1,1,2,2,0]].reshape(-1,2)
    _,ids=connected_components(coo_matrix((np.ones(len(edges)),edges.T),shape=(ix.max()+1,)*2),directed=False)
    labels=ids[ix.reshape(-1,3)[:,0]];grids=[]
    for label in np.unique(labels):
        choose=labels==label;v=tri[choose][:,[0,1,1,2,2,0]].reshape(-1,2,3);tex=uv[choose][:,[0,1,1,2,2,0]].reshape(-1,2,2)
        lo,hi=tex[:,:,1].min(),tex[:,:,1].max()
        if hi-lo<.008:continue
        strips=[]
        for h in np.linspace(lo+.0001,hi-.0001,28):
            good=((tex[:,0,1]-h)*(tex[:,1,1]-h)<=0)&(np.abs(tex[:,0,1]-tex[:,1,1])>.000001)
            if good.sum()<2:break
            uv1=tex[good];v1=v[good];t=(h-uv1[:,0,1])/(uv1[:,1,1]-uv1[:,0,1])
            x=uv1[:,0,0]+t*(uv1[:,1,0]-uv1[:,0,0]);pos=v1[:,0]+t[:,None]*(v1[:,1]-v1[:,0]);si=x.argsort()
            strips.append(np.stack([np.interp(np.linspace(x.min(),x.max(),13),x[si],pos[si,k]) for k in range(3)],1))
        if len(strips)!=28:continue
        g=np.array(strips)
        if g[0,:,2].mean()<g[-1,:,2].mean():g=g[::-1]
        if np.max(np.linalg.norm(np.diff(g,axis=0),axis=2))>7 or np.linalg.norm(np.diff(g[:,6],axis=0),axis=1).sum()<1.6:continue
        grids.append((g,mat[choose][0]))
    return grids

def bake(name,dump,writer):
    child=name=='Wren';sk=rig('Sample2' if child else 'Sample3');d=np.load(dump);gr=guides(d);assert len(gr)>25
    rng=np.random.default_rng(131+child);npts=19;span=np.linspace(0,1,npts)[None,:];pts=[];width=[];groups=[]
    weights=np.array([max(.2,np.linalg.norm(g[:,12]-g[:,0],axis=1).mean())**.8*(1.25 if m==17 else 1) for g,m in gr])
    for k,((g,m),n) in enumerate(zip(gr,np.ceil(weights/weights.sum()*(10400 if not child else 8300)).astype(int))):
        lane=(np.arange(n)[:,None]+rng.uniform(size=(n,1)))/n
        t=rng.uniform(.005,.038,(n,1))+span*rng.uniform(.87,.957,(n,1))
        u=12*np.clip(lane+.022*np.sin(6*t+4*lane)*np.sin(t*np.pi),0,1);j=np.minimum(11,u.astype(int));du=(u-j)[:,:,None]
        v=t*27;i=np.minimum(26,v.astype(int));dv=(v-i)[:,:,None]
        p=(g[i,j]*(1-du)+g[i,j+1]*du)*(1-dv)+(g[i+1,j]*(1-du)+g[i+1,j+1]*du)*dv
        norm=p-[0,0,129 if child else 160];norm[:,:,2]=np.maximum(.05,norm[:,:,2]);norm/=np.maximum(.001,np.linalg.norm(norm,axis=2,keepdims=True))
        lift=.13+.16*rng.random((n,1))+.15*np.sin(span*np.pi)+((rng.random((n,1))<.085)*.62)*span**1.8
        p+=norm*lift[:,:,None];pts.append(p);groups.extend([m]*n)
        width.append(rng.uniform(.018,.032,(n,1))*(1-.94*span**1.75))
    pts=np.concatenate(pts).astype('f');width=np.concatenate(width).astype('<f4')
    rests=pts.reshape(-1,3);ids=[];idx=[];wt=[];groups=np.repeat(groups,npts)
    for m in np.unique(groups):
        sel=np.flatnonzero(groups==m);vi=np.unique(d['faces'][d['mat']==m]);nearest=cKDTree(d['v'][vi]).query(rests[sel],k=1)[1]
        ids.extend(sel);idx.extend(d['idx'][vi[nearest]]);wt.extend(d['weights'][vi[nearest]])
    ix=np.argsort(ids);idx=np.array(idx)[ix];wt=np.array(wt)[ix]
    bones=d['names'];head='J_Bip_C_Head';tr=make(sk,data('SoloThreshold'+('8' if child else '9')),409);p,q=fk(sk,tr,[head]+list(bones[np.unique(idx)]))
    parts=[]
    for bi in np.unique(idx):
        n=bones[bi];where,slot=np.where((idx==bi)&(wt>.00001))
        if len(where):parts.append((where,wt[where,slot,None],(q[n]*R.from_quat(sk[n][2][3:7]).inv()).as_matrix(),p[n],rests[where]-sk[n][2][:3]))
    headrot=R.from_quat(sk[head][2][3:7]);hpos=sk[head][2][:3];refhead=(headrot*q[head].inv()).as_matrix()
    length=np.linalg.norm(np.diff(pts,axis=1),axis=2).sum(1)[:,None]
    at=span**1.9;phase=pts[:,0,0:1]*.11+pts[:,0,1:2]*.035;delay=rng.uniform(-.19,.19,(len(pts),1))
    soft=at*np.minimum(1.,length/27);flic=rng.uniform(.04,.12,(len(pts),1))
    # Head travel in centimetres per frame, evaluated in the character's rest axes.
    from relief_exit_blocking import position
    from scipy.ndimage import gaussian_filter1d
    path=p[head]+np.array([position(8 if child else 9,f/24) for f in range(409)])
    inertia=np.einsum('fij,fj->fi',refhead,gaussian_filter1d(np.gradient(path,axis=0),4,axis=0))
    with tempfile.TemporaryDirectory(dir=Path(dump).parent) as tmp:
        binary=Path(tmp)/'fiber-samples.bin';frames=range(0,409,2)
        with binary.open('wb') as stream:
            np.array([len(pts),npts,len(frames)],'<i4').tofile(stream);width.tofile(stream)
            for f in frames:
                acc=np.zeros_like(rests)
                for sel,infl,mat,loc,base in parts:acc[sel]+=infl*(base@mat[f].T+loc[f])
                posed=((acc-p[head][f])@refhead[f].T+hpos).reshape(pts.shape)
                phase0=f/24*1.65+phase+delay-span*1.2
                posed[:,:,0]+=soft*(1.63*np.sin(phase0)+.45*np.sin(phase0*1.87+delay*2)-1.22*inertia[f,0])+flic*span**2*np.sin(phase0*2+span*4)
                posed[:,:,1]+=soft*(.53*np.sin(phase0*.87)-1.05*inertia[f,1]);posed[:,:,2]+=soft*.38*np.cos(phase0)
                posed.astype('<f4').tofile(stream)
        folder=dest/'Grooms';folder.mkdir(exist_ok=True)
        subprocess.run([writer,binary,folder/('GR_LockNine_'+name+'.abc'),folder/('GC_LockNine_'+name+'.abc')],check=True)
    print(name,len(pts),'fibers on',len(gr),'locks',flush=True)
if __name__=='__main__':bake(*sys.argv[1:])
