"""Block the invitation, first pad contact, thumb closure and shared travelling grip."""
import json
import numpy as np
from scipy.spatial.transform import Rotation as R
from relief_grip_pose import Hand
from relief_exit_blocking import position
from relief_survivor_motion import make, fk, ik, data, gate, mix, weighted, rotate, save, unit, axes
from relief_vroid_motion import D


def perform():
    f = np.arange(409)
    fit = json.loads((D/'LockNine_GripPose.json').read_text())
    actors = []
    for i, name in ((9, 'Sera'), (8, 'Wren')):
        model = Hand(name)
        sk = model.sk
        side = model.side
        k = 'J_Bip_'+side+'_'
        tr = make(sk, data('SoloThreshold'+str(i)), len(f))
        world = np.array([position(i, n/24) for n in f])
        lean = gate(f, 106 if i==9 else 151, 165 if i==9 else 186)
        breath = np.sin(f*.051+i)*.55
        rotate(sk,tr,k+'Shoulder',(1,0,0),breath+lean*(-3.2 if i==9 else -2.0))
        p, _ = fk(sk,tr,[k+'Hand'])
        shoulder = world+p[k+'UpperArm']
        reach = np.linalg.norm(p[k+'Hand']-p[k+'LowerArm'],axis=1)+np.linalg.norm(p[k+'LowerArm']-p[k+'UpperArm'],axis=1)-1.1
        actors.append((i,model,tr,world,shoulder,reach))
    adult, child = actors
    rel = R.from_quat(fit['rotation'])
    src = axes(adult[1].joints[1,0],rel.apply(child[1].joints[1,0]))
    dest = axes(np.array([-.51,.19,-.84]),np.array([.68,.60,-.425]))
    walk = gate(f,214,240)*(1-gate(f,336,360))
    stride = np.sin((adult[3][:,1]-3769.)*.060)
    bank = R.from_euler('yz',np.column_stack((2.6*stride*walk+3*(1-gate(f,174,207)),2.2*walk*stride)),degrees=True)*R.from_matrix(dest@src.T)
    sep = bank.apply(fit['offset'])
    center = (adult[3]+child[3])*.5
    center[:,0]+=.6*walk*stride
    center[:,1]+=19.8+2.7*walk*stride
    center[:,2]=90.8-2.4*gate(f,185,219)+1.4*walk*stride+.7*gate(f,343,367)
    # Wren draws the joined hands a little closer before their first shared step.
    # Both wrists move in one frame of reference throughout the squeeze.
    answer=gate(f,198,211)*(1.-gate(f,215,236))
    center[:,0]-=1.6*answer
    center[:,1]+=1.2*answer
    center[:,2]+=2.35*answer
    # Approach from beyond the fingertips, arch over the web, then close around it.
    draw = 1-gate(f,154,191)
    child_offset=sep*.5+bank.apply(np.column_stack((11.8*draw,1.1*draw,-6.8*draw)))
    lo,hi,arc=fit['approach']
    pad_clearance=np.sin(np.pi*np.clip((f-lo)/(hi-lo),0,1))**2
    child_offset+=pad_clearance[:,None]*arc
    adult_offset=-sep*.5
    for _ in range(16):
        for actor,off in zip(actors,(adult_offset,child_offset)):
            delta = center+off-actor[4]
            center-=unit(delta)*np.maximum(np.linalg.norm(delta,axis=1)-actor[5],0)[:,None]
    for (i,m,tr,world,_,_),off in zip(actors,(adult_offset,child_offset)):
        young = i==8
        sk = m.sk
        k='J_Bip_'+m.side+'_'
        accept=gate(f,146,173) if young else gate(f,104,148)
        rot=bank*rel if young else bank
        ik(sk,tr,m.side,center+off-world,[8 if young else -10,-16,-12],accept)
        weighted(sk,tr,k+'Hand',rot*R.from_quat(sk[k+'Hand'][2][3:7]),accept)
        final=np.asarray(fit['child' if young else 'adult'])
        if not young:
            final[3]+=fit['little_clearance']
        start=final.copy()
        # Present two fingers with the thumb free, and leave space for the child's thumb.
        start[:,:3]*=np.array([.17,.16,.19,.25,.08])[:,None] if young else np.array([.42,.28,.72,.78,.12])[:,None]
        start[:,3]*=.55
        pre=m.pose_tracks(start)
        held=m.pose_tracks(final)
        for digit,row in enumerate(m.names):
            delay=([1.,0.,2.,4.,5.] if young else [0.,1.,1.,2.,7.])[digit]
            for j,b in enumerate(row):
                close=gate(f,(172 if young else 182)+delay+j*1.2,(191 if young else 194)+delay+j*.7)
                authored=mix(np.broadcast_to(pre[b],(len(f),4)),np.broadcast_to(held[b],(len(f),4)),close)
                tr[b][:,3:7]=mix(tr[b][:,3:7],authored,accept)
        from relief_refuge_gestures import before_offer
        before_offer(i,sk,tr)
        save('SoloThreshold'+str(i),tr)

