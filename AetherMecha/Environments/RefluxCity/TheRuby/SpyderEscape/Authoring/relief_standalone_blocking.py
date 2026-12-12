"""Blocking for the floor swarm. Mark the specific fallen keepers, travel between separate hunting lanes,
and converge on the existing breakup poses before the reactor's pressure front reaches the floor."""
import json,math
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter1d
from relief_cues import fallen_position
def build():
    folder=Path(__file__).resolve().parents[1]/'Source/Relief'
    d=json.loads((folder/'WarningPaths.json').read_text())
    src=np.array(d['frames']);size=np.array(d['size']);rng=np.random.default_rng(4594)
    # Keep the outlying silhouettes and the animals that have a share of the foreground.
    feeders=[12,25,57,53];n=len(feeders);dedicated=set(feeders)
    rest=sorted(set(range(62))-dedicated,key=lambda i:np.linalg.norm(src[70,i,:2]-src[0,i,:2]),reverse=True)
    ids=np.array(feeders+rest[:34]);sz=size[ids];rr=146*sz;ix,jx=np.triu_indices(len(ids),1)
    obs=np.array([[-405,1190,169],[486,1640,154],[746,1003,57],[-290,585,30],[196,1565,24],[735,1820,24],[-490,1488,24],[44,2135,24]])
    bodies=np.array([fallen_position(j)[:2] for j in range(6)])
    # The fall capture translates the pelvis sideways relative to the actor pivot.
    # Stage each jaw against the surviving shoulder/upper chest in the evaluated pose.
    posed=json.loads((folder/'FallenThermalPoses.json').read_text())
    for j,pose in enumerate(posed):
        yaw=math.radians(174+2*j)
        xy=np.array(pose['C_Chest'][:2])
        bodies[j]+=np.array([[math.cos(yaw),-math.sin(yaw)],[math.sin(yaw),math.cos(yaw)]])@xy
    bodies=bodies[[0,1,3,5]]
    anchors=[];angles=[]
    for j,b in enumerate(bodies):
        a=np.linspace(0,2*math.pi,160,endpoint=False)
        cand=b-sz[j]*(65*np.c_[-np.sin(a),np.cos(a)]-9*np.c_[np.cos(a),np.sin(a)])
        oc=np.min(np.linalg.norm(cand[:,None]-obs[None,:,:2],axis=2)-obs[None,:,2]-rr[j],axis=1)
        if j:oc=np.minimum(oc,np.min(np.linalg.norm(cand[:,None]-np.array(anchors)[None],axis=2)-rr[:j]-rr[j],axis=1))
        near=np.linalg.norm(cand-src[26,ids[j],:2],axis=1)
        best=np.argmax(np.minimum(oc,40)-near*.18)
        anchors.append(cand[best]);angles.append(np.degrees(a[best]))
    anchors=np.array(anchors);angles=np.array(angles)
    def ease(x):
        v=np.clip(x,0,1);return v*v*(3-2*v)
    ref=src[:,ids,:2];res=np.empty_like(ref)
    heading=rng.uniform(-1.4,1.4,len(ids));heading+=np.where(ref[0,:,1]>1500,np.pi,0.)
    direction=np.c_[np.sin(heading),np.cos(heading)];normal=np.c_[-direction[:,1],direction[:,0]]
    phases=rng.uniform(0,6.28,len(ids));speed=rng.uniform(.62,1.25,len(ids))
    low=np.array([-989,66]);high=np.array([999,2729])
    # Project nearby routes apart while keeping the planted feeders next to their own victim.
    for t in range(len(ref)):
        join=ease((t-92)/72)
        delta=speed*(t-34)*1.55
        goal=ref[t]+(1-join)*(direction*delta[:,None]+normal*(29*np.sin(t*.022+phases))[:,None])
        goal[:n]=anchors*(1-join)+join*ref[t,:n]
        p=goal.copy() if t==0 else res[t-1]+(goal-goalprev)+(.15+.85*join)*(goalprev-res[t-1])
        goalprev=goal
        if t>=164:p=ref[t].copy()
        else:
            for attempt in range(240):
                p=np.clip(p,low+rr[:,None],high-rr[:,None])
                diff=p[:,None]-obs[None,:,:2];l=np.linalg.norm(diff,axis=2);gap=rr[:,None]+obs[None,:,2]+5.-l
                p+=(diff/np.maximum(l[:,:,None],.001)*np.maximum(0,gap)[:,:,None]).sum(axis=1)
                v=p[ix]-p[jx];length=np.linalg.norm(v,axis=1);gap=rr[ix]+rr[jx]+5.-length
                if gap.max()<.005:break
                a=gap>0;pair=v[a]/np.maximum(length[a,None],.001)*gap[a,None]
                weights=np.where(np.arange(len(ids))<n,.018+join*.98,1.)
                w=weights[ix[a]]/(weights[ix[a]]+weights[jx[a]])
                np.add.at(p,ix[a],pair*w[:,None]*1.01);np.add.at(p,jx[a],-pair*(1-w[:,None])*1.01)
        res[t]=p
    diff=res[:,ix]-res[:,jx];v=np.diff(diff,axis=0)
    k=np.clip(-(diff[:-1]*v).sum(2)/((v*v).sum(2)+1e-9),0,1)
    clearance=(np.linalg.norm(diff[:-1]+v*k[:,:,None],axis=2)-rr[ix]-rr[jx]).min()
    assert clearance>3,clearance
    assert np.max(np.linalg.norm(res[165:]-ref[165:],axis=2))<.01
    vel=gaussian_filter1d(np.gradient(res,axis=0),3.7,axis=0)
    yaw=np.unwrap(np.arctan2(-vel[:,:,0],vel[:,:,1]),axis=0)*180/np.pi
    def facing(from_,to,w):return from_+((to-from_+180)%360-180)*w
    for t in range(len(res)):
        yaw[t,:n]=facing(angles,yaw[t,:n],ease((t-82)/38))
        yaw[t]=facing(yaw[t],src[t,ids,3],ease((t-138)/26))
    yaw=np.unwrap(np.deg2rad(yaw),axis=0)*180/np.pi
    # Reuse the existing pressure-front heights/timing once the two paths have met.
    rows=np.concatenate((res,src[:,ids,2:3],yaw[:,:,None]),axis=2)
    out={'ids':ids.tolist(),'feeding':feeders,'clearance':float(clearance),'frames':np.round(rows,3).tolist()}
    (folder/'LockNine_WarningBlocking.json').write_text(json.dumps(out,separators=(',',':')))
    print('Swept minimum clearance in cm',clearance,'feeder centers',res[26,:n].round(1),'body3 yaw',yaw[26,2],flush=True)
    travel=np.linalg.norm(np.diff(res[:67],axis=0),axis=2).sum(0)
    print('Hunter travel in first wide, min/median/max',np.percentile(travel[n:],[0,50,100]),flush=True)
if __name__=='__main__':build()
