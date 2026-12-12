"""Retain the Rocketbox seated poses and solve a cigarette draw and a sip in actor space."""
import gzip,json,math
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as R
from bar_timing import LENGTH
S=Path(__file__).resolve().parents[1]/'Source'
def unit(v):return v/max(1e-9,np.linalg.norm(v))
def axes(forward,across):
    f=unit(forward);a=unit(across-f*np.dot(f,across))
    return R.from_matrix(np.column_stack((f,a,np.cross(f,a))))
def align(a,b):
    a,b=unit(a),unit(b);cross=np.cross(a,b)
    return R.from_rotvec(unit(cross)*math.atan2(np.linalg.norm(cross),np.dot(a,b)))
def smooth(a,b,t):
    x=np.clip((t-a)/(b-a),0,1);return x*x*(3-2*x)
def gesture(f,spans):return sum(smooth(a,b,f)*(1-smooth(c,d,f)) for a,b,c,d in spans)
def solve(role):
    inp=json.load(gzip.open(S/(role+'_SeatedSource.json.gz'),'rt'));tracks=inp['tracks'];bones=inp['bones']
    arm='Bip01-L-';upper,lower,hand=[arm+n for n in ('UpperArm','Forearm','Hand')]
    aff=inp['transform'];world=R.from_quat(aff[3:7]);offset=np.array(aff[:3]);scale=aff[7]
    def worldpos(p):return (offset+world.apply(p*scale)).tolist()
    def finger(i,j):return arm+'Finger'+str(i)+(str(j) if j else '')
    props=[];maxmiss=0
    for f in range(LENGTH+1):
        pos={};q={};sz={}
        for n,(p,_,_) in bones.items():
            row=tracks[n][f];v=np.array(row[:3]);r=R.from_quat(row[3:7]);s=np.array(row[7:])
            if p in pos:v=pos[p]+q[p].apply(v*sz[p]);r=q[p]*r;s=sz[p]*s
            pos[n],q[n],sz[n]=v,r,s
        mouth=(pos['Bip01-MBottomLip']+pos['Bip01-MUpperLip'])/2
        forward=unit((pos['Bip01-MNose']-pos['Bip01-Head'])*[1,1,0]);side=np.cross(forward,[0,0,1])
        up=np.array([0.,0.,1.]);rest=q.copy()
        finger_axis=pos[finger(2,0)]-pos[hand]
        across=pos[finger(4,0)]-pos[finger(1,0)]
        if role=='Smoker':
            lift=gesture(f,[(-35,-7,13,43),(118,147,160,187),(249,277,291,317)])
            axis=unit(.54*side+.99*forward+(.12+.06*lift)*up)
            idle=mouth+side*(19.+.5*math.sin(f*.035))+forward*13.-up*23.
            base=idle*(1-lift)+(mouth+.35*forward+.9*side)*lift
            pinch=base+axis*2.15
            # Shape the two pinching fingers first. The off fingers close toward the palm.
            # Work in the actual Rocketbox palm plane so the bend axes follow the wrist.
            F=unit(finger_axis);A=unit(across-F*np.dot(F,across));P=unit(np.cross(F,A))
            angles=((0,0,0),(11,25,36),(15,31,40),(38,75,102),(44,86,114))
            bent={};knuckles={}
            for i in range(5):
                point=pos[finger(i,0)].copy();parent_q=q[hand]
                for j in range(3):
                    n=finger(i,j);p=bones[n][0]
                    oldvec=(pos[finger(i,j+1)]-pos[n]) if j<2 else .77*(pos[n]-pos[finger(i,1)])
                    inherited=parent_q*rest[p].inv()*rest[n]
                    ang=math.radians(angles[i][j])
                    direction=(F*math.cos(ang)+P*math.sin(ang)+A*{1:.022,2:-.012,3:-.064,4:-.12}.get(i,0.))
                    if i==0:direction=F*(.77-.16*j)+A*(-.32+.50*j)+P*(.58-.035*j)
                    r=align((inherited*rest[n].inv()).apply(oldvec),direction)*inherited
                    bent[n]=parent_q.inv()*r;knuckles[n]=point.copy()
                    point+=unit(direction)*np.linalg.norm(oldvec);parent_q=r
            contact=(knuckles[finger(1,2)]+knuckles[finger(2,2)])*.5
            reachdir=unit(-side*(.25+.20*lift)+forward*(.82-.74*lift)+up*(.52+.39*lift))
            change=axes(reachdir,np.cross(reachdir,axis))*axes(F,A).inv()
            wrist=pinch-change.apply(contact-pos[hand]);target_q=change*q[hand]
            glow=.21+.79*gesture(f,[(-12,9,13,31),(136,155,162,182),(268,284,292,315)])
            props.append(dict(base=worldpos(base),axis=world.apply(axis).tolist(),tip=worldpos(base+9.05*axis),glow=float(glow),scale=scale))
        else:
            lift=gesture(f,[(-8,18,28,57),(147,180,190,221),(291,319,331,355)])
            tilt=math.radians(5+43*lift);axis=up*math.cos(tilt)-forward*math.sin(tilt)
            radial=forward*math.cos(tilt)+up*math.sin(tilt)
            rim=mouth+.85*forward+.3*up;at_lip=rim-15.0*axis+4.15*radial
            idle=mouth+side*12.+forward*24.-up*30.
            base=idle*(1-lift)+at_lip*lift
            grip=base+axis*7.75
            # Fingers sweep down the near side of the pint, thumb across the opposite side.
            change=axes(-.70*side+.68*radial,-axis)*axes(finger_axis,across).inv()
            wrist=grip+side*4.9-radial*4.4-change.apply((pos[finger(2,0)]-pos[hand])*.48)
            target_q=change*q[hand]
            props.append(dict(base=worldpos(base),axis=world.apply(axis).tolist(),scale=scale))
        shoulder=pos[upper];length1=np.linalg.norm(pos[lower]-shoulder);length2=np.linalg.norm(pos[hand]-pos[lower])
        ray=unit(wrist-shoulder);dist=np.clip(np.linalg.norm(wrist-shoulder),abs(length1-length2)+.01,length1+length2-.01)
        pole=(side*.23-forward*.05-up if role=='Smoker' else side*.90-forward*.10-up*.75);bend=unit(pole-ray*np.dot(pole,ray))
        a=(length1**2-length2**2+dist**2)/(2*dist);joint=shoulder+ray*a+bend*np.sqrt(max(0,length1**2-a*a))
        goal=shoulder+ray*dist;wupper=align(pos[lower]-shoulder,joint-shoulder)*rest[upper]
        inherited=wupper*rest[upper].inv()
        wlower=align(inherited.apply(pos[hand]-pos[lower]),goal-joint)*inherited*rest[lower]
        if role=='Smoker':
            # Distribute pronation along the forearm; avoid a corkscrewed cuff.
            foredir=unit(goal-joint)
            v=(wlower*rest[lower].inv()).apply(across);w=change.apply(across)
            v=unit(v-foredir*np.dot(v,foredir));w=unit(w-foredir*np.dot(w,foredir))
            twist=math.atan2(foredir@np.cross(v,w),v@w)
            wlower=R.from_rotvec(foredir*twist*.78)*wlower
        def put(n,local):tracks[n][f][3:7]=local.as_quat().tolist()
        put(upper,rest[bones[upper][0]].inv()*wupper);put(lower,wupper.inv()*wlower);put(hand,wlower.inv()*target_q)
        maxmiss=max(maxmiss,np.linalg.norm(goal-wrist))
        if role=='Smoker':
            for n,local in bent.items():put(n,local)
        if role=='Beer':
            # Aim each phalanx at the next point on the cylinder, preserving skin/bone length.
            for i in range(5):
                previous=target_q;root=goal+change.apply(pos[finger(i,0)]-pos[hand]);point=root.copy()
                for j in range(3):
                    n=finger(i,j);p=bones[n][0];free=previous*rest[p].inv()*rest[n]
                    oldvec=(pos[finger(i,j+1)]-pos[n]) if j<2 else pos[n]-pos[finger(i,1)]
                    curl=[-1.15,-1.58,-2.05] if i==0 else [.93,1.43,1.98]
                    ang=curl[j];dest=grip+axis*((2-i)*1.55+(1.7 if i==0 else 0))+4.15*(side*math.cos(ang)+radial*math.sin(ang))
                    dq=align((free*rest[n].inv()).apply(oldvec),dest-point)
                    new=dq*free;put(n,previous.inv()*new);previous=new
                    point+=(new*rest[n].inv()).apply(oldvec)
    assert maxmiss<.4,(role,maxmiss)
    with gzip.open(S/(role+'_Rail.json.gz'),'wt') as fp:json.dump(dict(N=LENGTH+1,tracks=tracks),fp,separators=(',',':'))
    (S/(role+'_Prop.json')).write_text(json.dumps(props,separators=(',',':')))
    print(role,len(props),'maximum wrist reach error',maxmiss)
if __name__=='__main__':
    for role in ('Smoker','Beer'):solve(role)
