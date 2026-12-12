"""Distance-based rocker gait and saddle performance in centimetres, sampled at 24 fps."""
from pathlib import Path
import gzip,json,math
import numpy as np
from scipy.spatial.transform import Rotation as R
src=Path(__file__).resolve().parents[1]/'Source'
from pursuit_route import FPS,N,STRIDE,phase,path,distance,bend,axes
def lane(c):return 5.5*math.sin(c*.29)
def normalize(v):return v/max(np.linalg.norm(v),1e-9)
def align(a,b):
 a,b=normalize(a),normalize(b);n=np.cross(a,b)
 return R.from_rotvec(normalize(n)*math.atan2(np.linalg.norm(n),a@b))
def gait(f):
 t=f/FPS;c=phase(t);s=STRIDE*c;a=math.tau*c
 x,y,h=path(s,lane(c)-2.8*math.cos(a-.7));fwd,right=axes(h)
 pelvis=np.array([x,y,150+2.25*math.cos(2*a+.45)-2.0*abs(bend(s))])
 row=dict(center=pelvis.tolist(),heading=h,bank=-5.6*bend(s)+1.7*math.cos(a-.65),pitch=-1.8+.9*math.sin(2*a),feet={})
 for sg,side,off in [(-1,'Port',0),(1,'Starboard',.5)]:
    k=math.floor(c+off);u=c+off-k;pl=k-off+.255
    v=max(0.,(u-.515)/.485);travel=v**3*(10+v*(-15+6*v))
    p0=np.array(path(STRIDE*pl,sg*79.+lane(pl)));p1=np.array(path(STRIDE*(pl+1),sg*79.+lane(pl+1)))
    ex,ey,eh=p0*(1-travel)+p1*travel
    foot=np.array([ex,ey,12.7+30.*math.sin(math.pi*v)**1.85])
    hip=pelvis+np.array([right[0]*sg*60.,right[1]*sg*60.,0.])
    ax=normalize(foot-hip);dist=np.linalg.norm(foot-hip);assert dist<171.99,(f,side,dist)
    aft=np.array([-fwd[0]+.17*sg*right[0],-fwd[1]+.17*sg*right[1],0.]);aft=normalize(aft-ax*(aft@ax))
    knee=(foot+hip)*.5+aft*math.sqrt(86**2-(dist*.5)**2)
    row['feet'][side]=dict(hip=hip.tolist(),knee=knee.tolist(),ankle=foot.tolist(),toe=13.*math.sin(2*math.pi*v)*math.sin(math.pi*v),swing=v,heading=eh)
 return row
def pilot():
 bones=json.loads((src/'Spyder_Rig.json').read_text());ref={k:np.array(v[2][:3]) for k,v in bones.items()};base={k:R.from_quat(v[2][3:7]) for k,v in bones.items()};rows={};blink=[]
 for f in range(N+1):
    t=f/FPS;a=phase(t)*2*math.pi;ws={};at={};goals={};sc={}
    nod=1.2*math.cos(2*a-.6);look=-31*math.exp(-((t-5.6)/.85)**2)+64*math.exp(-((t-14.85)/1.02)**2)-38*math.exp(-((t-22.5)/.83)**2)+14*bend(distance(t))-20*math.exp(-((t-33.65)/.51)**2)
    turns={'J_Bip_C_Spine':[4.7+nod,.6*math.sin(a),0],'J_Bip_C_Chest':[2.2,-.65*math.cos(a),look*.14],
           'J_Bip_C_Neck':[-2+.35*nod,0,look*.33],'J_Bip_C_Head':[-3-.3*nod,.5*math.sin(a),look*.53]}
    def ik(pre,names,target,pole,palm):
        n,j,e=[pre+key for key in names];o=at[n];u=normalize(target-o)
        l=np.linalg.norm(ref[j]-ref[n]);m=np.linalg.norm(ref[e]-ref[j]);distance=np.clip(np.linalg.norm(target-o),abs(l-m)+.02,l+m-.03)
        along=(l*l-m*m+distance**2)/(2*distance);mid=o+u*along+normalize(pole-u*(u@pole))*math.sqrt(max(0,l*l-along**2))
        goals[n]=align(ref[j]-ref[n],mid-o)*base[n]
        goals[j]=align(ref[e]-ref[j],o+distance*u-mid)*base[j];goals[e]=palm*base[e]
    for n,(parent,local,world) in bones.items():
        par=ws.get(parent,R.identity());s=sc.get(parent,np.ones(3));loc=np.array(local[:3]);rot=R.from_quat(local[3:7])
        if n=='J_Bip_C_Hips':loc+=par.inv().apply(np.array([0.,-11.,64.+.45*math.cos(2*a-.9)])-ref[n])/s
        at[n]=at[parent]+par.apply(s*loc) if parent in at else loc;sc[n]=s*local[7:10]
        if n in turns:rot=rot*base[n].inv()*R.from_euler('xyz',turns[n],degrees=True)*base[n]
        for side,sg in [('L',1),('R',-1)]:
            pre='J_Bip_'+side+'_'
            if n==pre+'UpperLeg':ik(pre,['UpperLeg','LowerLeg','Foot'],np.array([sg*17.,48.,29.7]),np.array([sg*.20,1.,.24]),R.from_euler('x',2.,degrees=True))
            if n==pre+'UpperArm':
                # Horizontal relaxed palm; knuckles face forward around the vertical grip.
                ik(pre,['UpperArm','LowerArm','Hand'],np.array([sg*28.5,25.,77.8]),np.array([sg*.82,-.75,-1.]),R.from_euler('z',sg*69,degrees=True))
            if n.startswith(pre) and n[-1:] in '123' and any(x in n for x in ('Thumb','Index','Middle','Ring','Little')):
                rot=rot*base[n].inv()*R.from_euler('y',sg*(18 if 'Thumb' in n else 33),degrees=True)*base[n]
        if n in goals:rot=par.inv()*goals[n]
        ws[n]=par*rot;rows.setdefault(n,[]).append([*loc,*rot.as_quat(),*local[7:]])
    blink.append(max(math.exp(-((t-c)/.077)**2) for c in (1.4,5.1,8.7,12.0,16.2,20.6,25.1,29.4,33.2,38.3)))
 for n,r in rows.items():
    if np.max(np.abs(np.array(r)-r[0]))<1e-7:rows[n]=r[:1]
 with gzip.open(src/'Saddle.json.gz','wt') as f:json.dump(dict(N=N+1,tracks=rows,blink=blink),f,separators=(',',':'))
if __name__=='__main__':
 ride=[gait(i) for i in range(N+1)];(src/'Ride.json').write_text(json.dumps(ride,separators=(',',':')));pilot()
 print('Course metres',(distance(N/FPS)-distance(0))/100)
