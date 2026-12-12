"""An eight-count variation on the existing two-shot. Keep its source phase on both cuts."""
from pathlib import Path
import gzip, json
import numpy as np
from scipy.spatial.transform import Rotation as R

source=Path(__file__).resolve().parents[1]/'Source'
takes=source/'HouseMotion'
rigs=json.loads((source/'partner_rigs.json').read_text())
def smooth(t):
    t=np.clip(t,0,1)
    return t*t*(3-2*t)
def swell(t,a,b,c,d):
    return smooth((t-a)/(b-a))*(1-smooth((t-c)/(d-c)))
def unit(v):return v/max(1.e-8,np.linalg.norm(v))
def align(a,b):
    a,b=unit(a),unit(b)
    return R.from_quat(np.r_[np.cross(a,b),1.+np.clip(a@b,-.999999,1.)])
for rig in ('House','Sample1'):
    echo=rig=='Sample1';sg=-1 if echo else 1
    bones=rigs[rig]['bones']
    data=json.load(gzip.open(takes/('A_Ruby_FireDance_'+rig+'.json.gz'),'rt'))
    tracks={n:np.broadcast_to(data['tracks'].get(n,[ref]),(193,10)).copy() for n,(_,ref,_) in bones.items()}
    hip='J_Bip_C_Hips' if echo else 'Bip01-Pelvis'
    spine,chest,neck,head=(['J_Bip_C_Spine','J_Bip_C_Chest','J_Bip_C_Neck','J_Bip_C_Head'] if echo else ['Bip01-Spine','Bip01-Spine2','Bip01-Neck','Bip01-Head'])
    def limb(side,vroid,house):return 'J_Bip_'+side+'_'+vroid if echo else 'Bip01-'+side+'-'+house
    active_side='L' if echo else 'R'
    arm,fore,palm=[limb(active_side,a,b) for a,b in [('UpperArm','UpperArm'),('LowerArm','Forearm'),('Hand','Hand')]]
    for i in range(193):
        beat=((4657+i*206/192)-4670)/13.
        turn=swell(beat,.5 if echo else 0,3.35 if echo else 1.8,4.4 if echo else 3.0,7.25)
        invite=swell(beat,.5 if echo else 0,2.25 if echo else 1.65,3.8,6.8)
        settle=swell(beat,4.15,6.,6.65,8.)
        if turn+invite+settle==0:continue
        loc={n:v[i,:3].copy() for n,v in tracks.items()};quat={n:R.from_quat(v[i,3:7]) for n,v in tracks.items()}
        def fk():
            pos={};q={}
            for n,(p,_,_) in bones.items():
                if p not in q:pos[n]=loc[n];q[n]=quat[n]
                else:pos[n]=pos[p]+q[p].apply(loc[n]*bones[p][2][7:10]);q[n]=q[p]*quat[n]
            return pos,q
        ref,original=fk()
        def rotate_global(n,r):
            p=bones[n][0];pos,q=fk();quat[n]=q[p].inv()*r*q[n]
        def solve(chain,target):
            a,b,c=chain;pos,q=fk();p,e,h=[pos[n] for n in chain]
            axis=unit(target-p);l1=np.linalg.norm(e-p);l2=np.linalg.norm(h-e)
            dist=np.clip(np.linalg.norm(target-p),abs(l1-l2)+.1,l1+l2-.1)
            height=(l1*l1-l2*l2+dist*dist)/(2*dist)
            normal=(e-p)-axis*((e-p)@axis)
            elbow=p+height*axis+np.sqrt(max(0,l1*l1-height*height))*unit(normal)
            rotate_global(a,align(e-p,elbow-p));pos,q=fk()
            rotate_global(b,align(pos[c]-pos[b],p+dist*axis-pos[b]))
        up=1 if not echo else -1
        hip_turn=(36 if echo else -9)*turn
        p=bones[hip][0]
        loc[hip]+=original[p].inv().apply([sg*(2.8*turn+2.2*settle),0,-1.9*settle])/bones[p][2][7:10]
        for n,degrees in [(hip,hip_turn),(spine,(12 if echo else -9)*turn),(chest,(15 if echo else -9)*turn),(neck,(-12 if echo else 9)*turn),(head,(-8 if echo else 7)*turn)]:
            rotate_global(n,R.from_euler('z',degrees,degrees=True))
        for side in ('L','R'):
            chain=[limb(side,a,b) for a,b in [('UpperLeg','Thigh'),('LowerLeg','Calf'),('Foot','Foot')]]
            foot=chain[-1];free=side==active_side
            swing=R.from_euler('z',hip_turn*(.93 if free else .22),degrees=True)
            target=ref[foot].copy()
            if free:
                target=ref[hip]+swing.apply(ref[foot]-ref[hip]);target[2]+=2.6*(swell(beat,.55,1.55,1.9,3.1)+swell(beat,4.5,5.4,5.7,6.8))
            solve(chain,target);pos,q=fk();quat[foot]=q[chain[1]].inv()*swing*original[foot]
        pos,q=fk();shoulder=pos[arm];target=pos[palm].copy()
        # A loose palm opens towards the space between them at shoulder height.
        destination=shoulder+np.array([(-1 if active_side=='R' else 1)*up*9,up*30,2.5 if echo else 8.0])
        solve([arm,fore,palm],target+(destination-target)*invite*.77)
        for n in bones:
            tracks[n][i,:3]=loc[n];tracks[n][i,3:7]=quat[n].as_quat()
    data['tracks']={n:(v[:1] if np.max(abs(v-v[0]))<1e-7 else v).round(8).tolist() for n,v in tracks.items() if n in data['tracks'] or np.max(abs(v-v[0]))>1e-7}
    with gzip.open(takes/('A_RailTurn_'+rig+'.json.gz'),'wt') as f:json.dump(data,f,separators=(',',':'))

