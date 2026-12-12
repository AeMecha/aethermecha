"""Retarget the rifle performances and fit the service props to the actual working cast."""
from pathlib import Path
import json,gzip,math
import numpy as np
from scipy.spatial.transform import Rotation as R
def direction(a,b):
 a=a/np.linalg.norm(a);b=b/np.linalg.norm(b);v=np.cross(a,b);ln=np.linalg.norm(v)
 return R.from_rotvec(v*math.atan2(ln,a@b)/max(ln,.00001))
D=Path(__file__).resolve().parents[1]/'Source/Relief';refs=json.loads((D/'MotionReference.json').read_text())
for who in ['Ivo','Harlan','Vale']:
 sk=json.loads((D/(who+'.json')).read_text());base={n:R.from_quat(v[2][3:7]) for n,v in sk.items()};ref={n:np.array(v[2][:3]) for n,v in sk.items()}
 for mode in ['guard','withdraw']:
  tracks={};N=48 if mode=='guard' else 36;src=refs[mode]['samples']
  for f in range(N+1):
   v=f*32/N;j=min(31,int(v));w=v-j
   def pos(n):return (1-w)*np.array(src[j][n][:3])+w*np.array(src[j+1][n][:3])
   goals={};wr={};world={};at={};sc={}
   for side,s in [('L','l'),('R','r')]:
    pr='Bip01-'+side+'-';raw=lambda n:pos(n+'_'+s)
    for a,b,w1,w2 in [('Thigh','Calf','thigh','calf'),('Calf','Foot','calf','foot'),('Foot','Toe0','foot','ball')]:
     goals[pr+a]=direction(ref[pr+b]-ref[pr+a],raw(w2)-raw(w1))*base[pr+a]
    # Solve the arm around both grip locations; the support hand can slide a little as the patrol backs up.
    palm=raw('hand');target=np.array([palm[0],palm[1],palm[2]-6])
    wr[pr+'UpperArm']=(target,raw('lowerarm'),pr)
   for n,(par,loc,_) in sk.items():
    p=world.get(par,R.identity());trans=np.array(loc[:3]);rot=R.from_quat(loc[3:7]);scale=sc.get(par,np.ones(3))
    if n=='Bip01-Pelvis':trans+=p.inv().apply(np.array([pos('pelvis')[0]*.55,0,pos('pelvis')[2]-93]))/scale
    at[n]=at.get(par,np.zeros(3))+p.apply(trans*scale);sc[n]=np.array(loc[7:])*scale
    if n in wr:
     dest,bend,pr=wr[n];o=at[n];u=(dest-o)/np.linalg.norm(dest-o);upper=ref[pr+'Forearm']-ref[n];lower=ref[pr+'Hand']-ref[pr+'Forearm'];l=np.linalg.norm(upper);m=np.linalg.norm(lower)
     dn=np.clip(np.linalg.norm(dest-o),abs(l-m)+.1,l+m-.2);a=(l*l-m*m+dn*dn)/(2*dn)
     k=bend-o;k-=u*(u@k);k/=max(np.linalg.norm(k),.001);joint=o+a*u+math.sqrt(max(l*l-a*a,0))*k
     goals[n]=direction(upper,joint-o)*base[n];goals[pr+'Forearm']=direction(lower,o+u*dn-joint)*base[pr+'Forearm']
     hand=pr+'Hand';child=next((z for z,b in sk.items() if b[0]==hand and 'Finger1' in z),None)
     if child:goals[hand]=direction(ref[child]-ref[hand],pos('index_01_'+('l' if 'L-' in pr else 'r'))-dest)*base[hand]
    if n in ['Bip01-Spine','Bip01-Spine1','Bip01-Spine2','Bip01-Head','Bip01-Neck']:
     off=(3.0 if n in ['Bip01-Neck','Bip01-Head'] else -2.2);goals[n]=R.from_euler('xyz',[off,0,-2.7],degrees=True)*p*rot
    if n in goals:rot=p.inv()*goals[n]
    if 'Finger' in n:
     side=1 if '-L-' in n else -1;rot=rot*base[n].inv()*R.from_euler('y',side*(18 if 'Finger0' in n else 24),degrees=True)*base[n]
    world[n]=p*rot
    if n in goals or n=='Bip01-Pelvis' or 'Finger' in n:tracks.setdefault(n,[]).append([*trans,*rot.as_quat(),*loc[7:]])
  with gzip.open(D/(who+'_'+mode+'.json.gz'),'wt') as o:json.dump({'total':N+1,'tracks':tracks},o)

