"""Lock the two barefoot support pads to the clearing during the opening sway."""
import json
import numpy as np
from scipy.spatial.transform import Rotation as R
from geography import ROOT, GROVES

def plant_opening(rows, ref, time):
    mask = np.rint(time * 24) < GROVES[0][1]
    t = time[mask]
    n = len(t)
    memo = {}
    def unit(v):
        return v / np.maximum(1e-10, np.linalg.norm(v, axis=1))[:,None]
    def fk(k):
        if k not in memo:
            p, local, world = ref[k]
            if p not in ref:
                memo[k] = (np.tile(world[:3], (n,1)), R.from_quat(np.tile(world[3:], (n,1))))
            else:
                x, r = fk(p)
                v = rows[k][mask] if k in rows else np.tile(local, (n,1))
                memo[k] = (x + r.apply(100*v[:,:3]), r * R.from_quat(v[:,3:]))
        return memo[k]
    def set_world(k, rot):
        rows[k][mask,3:] = (fk(ref[k][0])[1].inv()*rot).as_quat()
        memo.pop(k,None)
    def aim(k, child, goal):
        neutral = fk(ref[k][0])[1]*R.from_quat(ref[k][1][3:])
        a = unit(neutral.apply(np.tile(ref[child][1][:3],(n,1))))
        b = unit(goal)
        q = np.c_[np.cross(a,b), 1+(a*b).sum(1)]
        set_world(k,R.from_quat(q)*neutral)
    verts = json.loads((ROOT/'Source/plantar_weights.json').read_text())
    hips = 'J_Bip_C_Hips'
    rows[hips][mask,:3] += .01*fk(ref[hips][0])[1].inv().apply(np.tile([0,0,-7.2],(n,1)))
    for side, sign in [('L',1),('R',-1)]:
        upper,knee,foot,toe = ['J_Bip_'+side+'_'+s for s in ('UpperLeg','LowerLeg','Foot','ToeBase')]
        ref_ankle=np.array(ref[foot][2][:3])
        pts=np.array([p for p,g in verts if sign*p[0]>0])
        heel=pts[pts[:,1]<-3]
        ball=pts[(pts[:,1]>5)&(pts[:,1]<11)]
        hp=heel[heel[:,2].argmin()];bp=ball[ball[:,2].argmin()]
        pitch=np.degrees(np.arctan2(hp[2]-bp[2],bp[1]-hp[1]))
        weight=.5+.5*sign*np.sin(.73*t+.64)
        yaw=(fk(foot)[1]*R.from_quat(ref[foot][2][3:]).inv()).as_euler('xyz',degrees=True)[:,2]
        turn=R.from_euler('z',(.18*yaw+.82*np.median(yaw))[:,None],degrees=True)
        plane=turn*R.from_euler('x',(pitch+2.2-1.9*(1-weight)**2)[:,None],degrees=True)
        pivot=bp-ref_ankle
        target=fk(foot)[0].copy()
        center=np.median(target[:,:2]+plane.apply(pivot)[:,:2],axis=0)
        target[:,:2]=center-plane.apply(pivot)[:,:2]
        target[:,2]=-plane.apply(pivot)[:,2]-.43
        start=fk(upper)[0]
        axis=unit(target-start)
        l1=100*np.linalg.norm(ref[knee][1][:3])
        l2=100*np.linalg.norm(ref[foot][1][:3])
        distance=np.clip(np.linalg.norm(target-start,axis=1),abs(l1-l2)+.02,l1+l2-.06)
        pole=np.tile([sign*.15,1.,0.],(n,1))
        bend=unit(pole-axis*(axis*pole).sum(1)[:,None])
        along=(l1*l1-l2*l2+distance**2)/(2*distance)
        thigh=axis*along[:,None]+bend*np.sqrt(np.maximum(0,l1*l1-along**2))[:,None]
        for b in (upper,knee,foot,toe):memo.pop(b,None)
        aim(upper,knee,thigh)
        aim(knee,foot,axis*distance[:,None]-thigh)
        for b in (foot,toe):set_world(b,plane*R.from_quat(ref[b][2][3:]))
