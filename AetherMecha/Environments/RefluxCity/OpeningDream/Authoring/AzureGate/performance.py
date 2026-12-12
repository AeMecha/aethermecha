"""Shape the platform idles from the fitted cast poses. Wrist targets are in skeleton space."""
from pathlib import Path
import json,gzip,sys
import numpy as np
from scipy.spatial.transform import Rotation as R
source=Path(__file__).resolve().parents[2]/'Source'
def unit(v):return v/np.linalg.norm(v)
def between(a,b):
    a,b=unit(a),unit(b);v=np.cross(a,b)
    return R.from_quat(np.r_[v,1+np.dot(a,b)])
def orientation(v,w):
    x=unit(v);y=unit(w-x*np.dot(w,x))
    return R.from_matrix(np.stack((x,y,np.cross(x,y)),axis=1))
for index,name in enumerate(('Harlan','Ivo','Tomas','Commuter')):
    if __name__=='__main__' and len(sys.argv)>1 and name not in sys.argv[1:]:continue
    standing=name=='Commuter'
    pose=json.loads((source/('Platform_'+('patron' if standing else 'miner')+'_pose.json')).read_text())
    pocket_targets=json.loads((source/'AzureGate/Tomas_JacketPockets.json').read_text())['targets'] if name=='Tomas' else None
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
        # Smooth attacks and longer releases; the trainside acknowledgement reads in the 45–49 s take.
        t=frame/24
        def pulse(start,peak,hold,end):
            def ease(v):
                v=np.clip(v,0,1)
                return v*v*(3.-2*v)
            return ease((t-start)/(peak-start))*(1.-ease((t-hold)/(end-hold)))
        glance=pulse(4.93-.24*index,5.89-.19*index,6.49-.09*index,7.80)
        settle=pulse(.20+.14*index,1.27+.19*index,2.35+.10*index,3.66+.15*index)
        reaching=pulse(5.16-.21*index,6.22-.14*index,6.58,7.86)
        side_turn=(1,-1,1,-1)[index]
        sp='J_Bip_C_Chest' if standing else 'Bip01-Spine1'
        rotate_global(sp,[(1.8 if standing else -10-index*.9)+1.65*np.sin(phase)-4.1*settle+3.2*glance,1.1*np.cos(phase)+2.6*side_turn*glance,2.2*np.sin(phase)+5.6*side_turn*glance])
        head='J_Bip_C_Head' if standing else 'Bip01-Head'
        rotate_global(head,[2.1*np.cos(phase)-7.0*glance+4.6*settle,1.5*np.sin(phase)-3.*side_turn*glance,5.3*np.sin(phase-.8)+side_turn*(20.*glance-8.5*settle)])
        if not standing:
            # Eyelid bones are in centimetres. Move the two lids toward each other in head space.
            for eyelid in ('R','L'):
                closure=pulse(.59+index*.33,.66+index*.33,.68+index*.33,.78+index*.33)+pulse(5.38+index*.19,5.45+index*.19,5.48+index*.19,5.61+index*.19)
                for suffix,delta in [('Top',-.80),('Bottom',.19)]:
                    bn='Bip01-'+eyelid+'EyeBlink'+suffix
                    loc[bn]+=joint(pose[bn][0])[1].inv().apply([0,0,delta*closure]);globals_.clear()

        for side,sign in [('L',1),('R',-1)]:
            prefix='J_Bip_'+side+'_' if standing else 'Bip01-'+side+'-'
            upper,fore,hand=(prefix+k for k in (('UpperArm','LowerArm','Hand') if standing else ('UpperArm','Forearm','Hand')))
            shoulder,uq=joint(upper);elbow,eq=joint(fore);wrist,hq=joint(hand)
            if standing:
                h=joint('J_Bip_C_Hips')[0]
                # Keep the wrists beside the hips. A small breathing sway lets
                # the finger roll read without sending either elbow up.
                goal=h+np.array([-sign*(24.3+.38*np.sin(phase+sign)),
                                 -6.1+.75*np.cos(phase+.6*sign),
                                 -5.4+.54*np.sin(phase+sign)])
                pole=np.array([-sign*.50,.80,-.25])
            else:
                thigh=joint(prefix+'Thigh')[0];knee=joint(prefix+'Calf')[0]
                fraction=.40+.06*index+.045*sign+.035*np.sin(phase)
                fraction+=(.125 if side=='L' else -.075)*reaching
                goal=thigh+(knee-thigh)*fraction+[sign*(1.9+1.1*reaching),-1.1,9.2+.35*np.cos(phase+sign)+1.6*reaching]
                pole=np.array([sign*.54,-1.,-.12])
                if name=='Tomas':
                    # Both cuffs remain seated on the bound openings while the chest turns.
                    goal=np.array(pocket_targets[side]['wrist'])
                    pole=np.array([sign*.85,-.66,-.18])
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
            if standing:
                aim=[sign*.08,-.19+.045*np.sin(phase+sign),-1.]
                cross=[-.04*sign,-1.,.16]
            elif pocket_targets:
                aim=pocket_targets[side]['aim'];cross=pocket_targets[side]['cross']
            hand_q=orientation(np.array(aim),np.array(cross))*src.inv()*R.from_quat(pose[hand][2][3:])
            set_rotation(hand,hand_q)
            if standing:
                # Author flexion in each digit's bind-space hinge. The palm can
                # turn over without turning a knuckle bend into a sideways twist.
                for fi,finger in enumerate(('Index','Middle','Ring','Little')):
                    delay=.11*fi
                    offer=pulse(5.17+delay,5.79+delay,5.94+delay,6.50+delay)
                    gather=pulse(5.91+delay,6.58+delay,6.76+delay,7.61+delay)
                    release=pulse(.10+delay,.60+delay,.75+delay,1.54+delay)
                    if side=='R':
                        offer=.74*pulse(5.33+delay,6.01+delay,6.17+delay,6.89+delay)
                        gather=.79*pulse(6.17+delay,6.85+delay,6.96+delay,7.64+delay)
                    rest=np.array([19.+3.*fi,24.+4.*fi,11.+2.*fi])
                    curl=rest+np.array([24.,41.,19.])*gather*(1.-.07*fi)
                    curl-=np.array([13.,18.,8.])*(offer+.46*release)
                    for k,angle in enumerate(curl,1):
                        bone=prefix+finger+str(k);child=bone+'_end' if k==3 else prefix+finger+str(k+1)
                        neutral=pose[bone][3];v=unit(np.subtract(pose[child][3][:3],neutral[:3]))
                        hinge=unit(np.cross(v,[0.,0.,-1.]))
                        flex=R.from_rotvec(hinge*np.radians(angle))
                        if k==1:
                            spread=sign*(fi-1.35)*(2.8+4.3*offer-2.5*gather)
                            flex=R.from_euler('z',spread,degrees=True)*flex
                        rot[bone]=R.from_quat(pose[pose[bone][0]][3][3:]).inv()*flex*R.from_quat(neutral[3:])
                        globals_.clear()
                # Thumb pad approaches the curled index from the side, then releases.
                press=pulse(5.86,6.58,6.78,7.63) if side=='L' else .70*pulse(6.06,6.87,7.04,7.85)
                for k,fraction in [(1,.28+.33*press),(2,.15+.22*press),(3,.08+.16*press)]:
                    bn=prefix+'Thumb'+str(k);child=prefix+'Thumb'+str(k+1) if k<3 else bn+'_end'
                    pos,q=joint(bn);toward=joint(prefix+'Index3')[0]-pos
                    target=between(joint(child)[0]-pos,toward)
                    set_rotation(bn,R.from_rotvec(target.as_rotvec()*fraction)*q)
            elif pocket_targets:
                # Preserve the broad palm and extend the bent work-glove fingers inside the pocket.
                for fi in (0,1,2,3,4):
                    for suffix in ('','1','2'):
                        bn=prefix+'Finger'+str(fi)+suffix
                        ref=R.from_quat(pose[pose[bn][0]][3][3:]).inv()*R.from_quat(pose[bn][3][3:])
                        rot[bn]=ref*R.from_rotvec((ref.inv()*rot[bn]).as_rotvec()*(.70 if fi==0 else .26))
                globals_.clear()
        for n in bones:tracks[n].append(np.r_[loc[n],rot[n].as_quat()].round(8).tolist())
    with gzip.open(source/'AzureGate'/('Wait_'+name+'.json.gz'),'wt') as f:json.dump(tracks,f,separators=(',',':'))

