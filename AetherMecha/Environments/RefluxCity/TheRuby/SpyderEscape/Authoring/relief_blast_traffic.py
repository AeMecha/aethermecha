"""Route the pack into two opposing service aisles ahead of the pressure front."""
from pathlib import Path
import numpy as np, math, json
from scipy.ndimage import gaussian_filter1d
def build():
    d=Path(__file__).resolve().parents[1]/'Source/Relief'
    earlier=json.loads((d/'LockNine_WarningBlocking.json').read_text());ids=np.array(earlier['ids'])
    sizes=np.array(json.loads((d/'WarningPaths.json').read_text())['size'])[ids]
    p=np.asarray(earlier['frames'])[104,:,:2].copy();v=np.zeros_like(p);n=len(p);start=802
    sign=np.where(p[:,1]>1300,1.,-1.);width=146*sizes
    sign[(p[:,0]<-465) & (p[:,1]>1220)]=1.
    sign[ids==43]*=-1.
    targets=np.where(sign>0,2660,190)
    ix,jx=np.triu_indices(n,1)
    # Once near an end wall the animal cuts across it toward an opening or a corner of the shutter.
    side=np.where(p[:,0]>80,1.,-1.);edgeturn=np.clip((280-np.abs(targets-p[:,1]))/280,0,1)
    targetx=np.where(sign>0,62,-550)
    side[ids==43]*=-1.
    obstacle=np.array([[-403,1189,137],[484,1638,135]])
    paths=[p.copy()];rates=74+(np.arange(n)*19%45)
    for f in range(start+1,904):
        edge=np.clip((365-np.abs(targets-p[:,1]))/295,0,1)
        delta=(targetx-p[:,0]);dir_x=.19*np.tanh(delta/190)+side*.98*edge
        direc=np.c_[dir_x,sign*(1-edge*.97)]
        # Bend before making contact with the two vehicles, never wait at their hulls.
        for x,y,rr in obstacle:
            dx=p[:,0]-x;dy=(y-p[:,1])*sign
            close=np.clip((rr+width+120-np.abs(dx))/120,0,1)*np.clip((398-dy)/165,0,1)*np.clip((dy+112)/110,0,1)
            direc[:,0]+=np.where(dx<0,-1.,1.)*.95*close
            direc[:,1]*=(1-.56*close)
        direc/=np.maximum(.01,np.linalg.norm(direc,axis=1)[:,None])
        desired=direc*rates[:,None];v+=(desired-v)*.14
        prev=p.copy();p+=v/24
        for _ in range(28):
            p=np.clip(p,[-970,82],[980,2715])
            for x,y,rr in obstacle:
                diff=p-[x,y];ln=np.linalg.norm(diff,axis=1);gap=np.maximum(0,(rr+width-ln)*min(1,(f-start)/.45/24))
                p+=(diff/np.maximum(ln[:,None],.01))*gap[:,None]
            diff=p[ix]-p[jx];l=np.linalg.norm(diff,axis=1);g=width[ix]+width[jx]+8-l
            if g.max()<.005:break
            sel=g>0;adj=.51*diff[sel]/np.maximum(l[sel,None],.01)*g[sel,None]
            np.add.at(p,ix[sel],adj);np.add.at(p,jx[sel],-adj)
        v=.8*v+.2*(p-prev)*24;paths.append(p.copy())
    xy=np.array(paths)
    vel=np.gradient(xy,axis=0);theta=np.unwrap(np.arctan2(-vel[:,:,0],vel[:,:,1]),axis=0)
    yaw=np.degrees(gaussian_filter1d(theta,1.9,axis=0))
    original=np.array(earlier['frames'])[104,:,3]
    yaw+=360*np.round((original-yaw[0])/360)[None,:]
    blend=np.clip(np.arange(len(yaw))/16,0,1);blend=blend*blend*(3-2*blend)
    yaw=original[None,:]*(1-blend[:,None])+yaw*blend[:,None]
    hit=[]
    for k,i in enumerate(ids):
        f=868
        for _ in range(4):f=min(897,868+max(1,round(np.linalg.norm(xy[f-start,k]-[486,1640])/79)))
        hit.append(f)
    min_speed=min(np.linalg.norm(np.diff(xy[824-start:h-start+1,k],axis=0),axis=1).min()*24 for k,h in enumerate(hit))
    gap=(np.linalg.norm(xy[:,ix]-xy[:,jx],axis=2)-width[ix]-width[jx]).min()
    print('Pack: %d routes, minimum travel speed after turn %.1f cm/s, clearance between footprints %.2f cm'%(n,min_speed,gap))
    print('slowest IDs', sorted((round(np.linalg.norm(np.diff(xy[24:h-start+1,k],axis=0),axis=1).min()*24,1),int(i)) for k,(i,h) in enumerate(zip(ids,hit)))[:8])
    assert min_speed>6 and gap>4.8
    (d/'LockNine_BlastTraffic.json').write_text(json.dumps(dict(ids=ids.tolist(),start=start,hit=hit,size=sizes.tolist(),frames=np.round(np.dstack([xy,yaw]),3).tolist()),separators=(',',':')))
if __name__=='__main__':build()

