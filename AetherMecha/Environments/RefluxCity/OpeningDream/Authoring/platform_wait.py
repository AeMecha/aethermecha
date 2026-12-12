"""Shape the platform idles from the fitted cast poses. Wrist targets are in skeleton space."""
from pathlib import Path
import json,gzip
import numpy as np
from scipy.spatial.transform import Rotation as R
source=Path(__file__).resolve().parents[1]/'Source'
def unit(v):return v/np.linalg.norm(v)
def between(a,b):
    a,b=unit(a),unit(b);v=np.cross(a,b)
    return R.from_quat(np.r_[v,1+np.dot(a,b)])
def orientation(v,w):
    x=unit(v);y=unit(w-x*np.dot(w,x))
    return R.from_matrix(np.stack((x,y,np.cross(x,y)),axis=1))
for index,name in enumerate(('Harlan','Ivo','Tomas','Commuter','Operator')):
    standing=name=='Commuter'
    driver=name=='Operator'
    pose=json.loads((source/('Platform_'+('patron' if standing else 'miner')+'_pose.json')).read_text())
    bones=list(pose);tracks={n:[] for n in bones}
    for frame in range(193):
        phase=2*np.pi*frame/192+index*.83
        loc={n:np.array(p[1][:3]) for n,p in pose.items()}
        rot={n:R.from_quat(p[1][3:]) for n,p in pose.items()}
        globals_={}
        def joint(n):
            if n not in globals_:
                parent=pose[n][0]
                if parent in pose:
                    pos,ori=joint(parent)
                    # VRoid's imported root stores a scale of 100.
                    globaldelta=np.subtract(pose[n][2][:3],pose[parent][2][:3])
                    factor=np.linalg.norm(globaldelta)/max(np.linalg.norm(loc[n]),1.e-12)
                    globals_[n]=pos+ori.apply(loc[n]*factor),ori*rot[n]
                else:globals_[n]=(loc[n],rot[n])
            return globals_[n]
        def set_rotation(n,new):
            parent=pose[n][0];rot[n]=joint(parent)[1].inv()*new;globals_.clear()
        def rotate_global(n,angles):
            set_rotation(n,R.from_euler('xyz',angles,degrees=True)*joint(n)[1])
        sp='J_Bip_C_Chest' if standing else 'Bip01-Spine1'
        rotate_global(sp,[(1.8 if standing else -10-index*.9)+1.3*np.sin(phase),.65*np.cos(phase),1.4*np.sin(phase)])
        head='J_Bip_C_Head' if standing else 'Bip01-Head'
        rotate_global(head,[1.2*np.cos(phase),1.1*np.sin(phase),4.5*np.sin(phase-.8)])
        if driver:
            # His head tracks the running line, with a small instrument glance.
            nose=joint('Bip01-MNose')[0]-joint('Bip01-Head')[0]
            heading=np.degrees(np.arctan2(nose[1],nose[0]))
            rotate_global(head,[2.4*np.cos(phase),0.,90.-heading+3.*np.sin(phase)])
        for side,sign in [('L',1),('R',-1)]:
            prefix='J_Bip_'+side+'_' if standing else 'Bip01-'+side+'-'
            upper,fore,hand=(prefix+k for k in (('UpperArm','LowerArm','Hand') if standing else ('UpperArm','Forearm','Hand')))
            shoulder,uq=joint(upper);elbow,eq=joint(fore);wrist,hq=joint(hand)
            if standing:
                h=joint('J_Bip_C_Hips')[0];goal=h+[-sign*(17.8+.85*np.sin(phase)), -5+1.6*np.cos(phase+sign),-2.6+.6*np.sin(phase)]
                pole=np.array([-sign*.32,.72,-.42])
            elif driver:
                # Stick gimbals stay fixed to the console. Palms cover their handles.
                goal=np.array([sign*31.2,33.2,104.6])
                pole=np.array([sign*.72,-.9,-.5])
            else:
                thigh=joint(prefix+'Thigh')[0];knee=joint(prefix+'Calf')[0]
                fraction=.40+.06*index+.045*sign+.035*np.sin(phase)
                goal=thigh+(knee-thigh)*fraction+[sign*1.9,-1.1,9.2+.35*np.cos(phase+sign)]
                pole=np.array([sign*.54,-1.,-.12])
            axis=unit(goal-shoulder);length=np.linalg.norm(goal-shoulder)
            a=np.linalg.norm(elbow-shoulder);b=np.linalg.norm(wrist-elbow)
            reach=np.clip(length,abs(a-b)+.1,a+b-.45);goal=shoulder+axis*reach
            height=(a*a-b*b+reach*reach)/(2*reach)
            bend=shoulder+axis*height+unit(pole-axis*np.dot(axis,pole))*np.sqrt(max(.01,a*a-height*height))
            set_rotation(upper,between(elbow-shoulder,bend-shoulder)*uq)
            elbow,eq=joint(fore);wrist,hq=joint(hand)
            set_rotation(fore,between(wrist-elbow,goal-elbow)*eq)
            # Preserve relaxed finger curl and align the palm along the thigh or side seam.
            indexknuckle=prefix+('Index1' if standing else 'Finger1')
            pinky=prefix+('Little1' if standing else 'Finger4')
            knuckles=[np.array(pose[x][2][:3]) for x in (indexknuckle,pinky)]
            start=np.array(pose[hand][2][:3]);src=orientation((knuckles[0]+knuckles[1])/2-start,knuckles[0]-knuckles[1])
            aim=[.10*sign,-.28,-1] if standing else [-.14*sign,1.,-.38]
            cross=[0,-1,.25] if standing else [-sign,-.15,0]
            if driver:
                aim=[-sign*.17,1.,.04];cross=[-.1*sign,0.,1.]
            hand_q=orientation(np.array(aim),np.array(cross))*src.inv()*R.from_quat(pose[hand][2][3:])
            set_rotation(hand,hand_q)
            if driver:
                for j in (1,2,3,4):
                    knuckle=prefix+'Finger'+str(j)
                    for depth,direction in [(0,[-sign*.75,.63,-.06]),(1,[-sign*.95,-.20,-.11]),(2,[-sign*.48,-.77,-.13])]:
                        bone=knuckle if depth==0 else knuckle+str(depth)
                        p0,q0=joint(bone)
                        child=knuckle+str(depth+1) if depth<2 else None
                        v=(joint(child)[0]-p0) if child else q0.apply([1.,0.,0.])
                        set_rotation(bone,between(v,np.array(direction))*q0)
        for n in bones:tracks[n].append(np.r_[loc[n],rot[n].as_quat()].round(8).tolist())
    with gzip.open(source/('PlatformWait_'+name+'.json.gz'),'wt') as f:json.dump(tracks,f,separators=(',',':'))

