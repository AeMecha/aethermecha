"""Bake the warning crowd with swept footprint clearance using the capture's 145.36 cm maximum radius."""
from pathlib import Path
import numpy as np,json,math
rng=np.random.default_rng(596150);count=62;sizes=rng.uniform(.67,.92,count);radii=146*sizes
obs=np.array([[-405.,1190.,169.],[486,1640,154.],[746,1003,57.],[-290,585,30.],[196,1565,24.],[735,1820,24.],[-490,1488,24.],[44,2135,24.]])
lo=np.array([-990.,65.]);hi=np.array([1000.,2730.]);pos=[];ii,jj=np.triu_indices(count,1);required=radii[ii]+radii[jj]+9
for i,r in enumerate(radii):
 candidates=rng.uniform(lo+r+4,hi-r-4,(2400,2))
 if i<28:candidates=candidates[(candidates[:,1]>760)&(candidates[:,1]<2290)]
 clear=(np.linalg.norm(candidates[:,None,:]-obs[None,:,:2],axis=2)-obs[None,:,2]-r-9).min(axis=1)
 if pos:clear=np.minimum(clear,(np.linalg.norm(candidates[:,None,:]-np.array(pos),axis=2)-radii[:i]-r-9).min(axis=1))
 pos.append(candidates[clear.argmax()])
p=np.array(pos);theta=rng.uniform(-np.pi,np.pi,count);vel=np.stack((np.cos(theta),np.sin(theta)),1)*50
spin=rng.uniform(.17,.57,count);phase=rng.uniform(0,math.tau,count);speed=rng.uniform(83,150,count);sense=np.where(np.arange(count)%5==0,-1,1);frames=[];lift=[];angles=[];last=vel.copy()
# Assign each animal a destination or a listening position. The same swept radii
# constrain feeding, searching and charging paths, including during the pressure front.
from relief_cues import fallen_position,MECH
start=p.copy();roles=[];goals=[];fallen=np.array([fallen_position(j)[:2] for j in range(6)])
for i,(pt,r) in enumerate(zip(p,radii)):
 role=('listen','forage','hunt','search','breach','breach','search','hunt')[i%8];roles.append(role)
 if role=='listen':goal=pt
 elif role in ('forage','hunt'):goal=fallen[np.argmin(np.linalg.norm(fallen-pt,axis=1))]+[37*math.cos(i),47*math.sin(i)]
 elif role=='breach':goal=np.array(MECH[i%2])+np.array([math.cos(phase[i]),math.sin(phase[i])])*(176+r)
 else:goal=np.array([(-1 if pt[0]>0 else 1)*(430+i%4*70),min(2540.,pt[1]+640-120*(i%3))])
 goals.append(goal)
goals=np.array(goals);roles=np.array(roles)
for frame in range(610,903):
 tm=(frame-698)/24;dw=p-np.array([432.,1510.]);l=np.linalg.norm(dw,axis=1);direction=dw/(l[:,None]+.01)
 goal=goals-p;length_goal=np.linalg.norm(goal,axis=1)
 direction=goal/(length_goal[:,None]+.001);desired=direction*(speed*np.clip(length_goal/87,0,1))[:,None]
 still=(roles=='listen')|((roles=='forage')&(length_goal<47));desired[still]=0
 orient=np.where((roles=='listen')[:,None],np.array(MECH[1])-p,goal)
 early=(roles=='hunt')&(frame<724+np.arange(count)%5*7);desired[early]*=.24
 # Avoid neighbors before the hard footprint test so forelimbs carry weight through the turn.
 d=p[ii]-p[jj];length=np.linalg.norm(d,axis=1);n=d/(length[:,None]+1.e-6);push=np.clip((required+35-length)/34,0,1)**2
 bias=np.zeros_like(p);np.add.at(bias,ii,n*(push*63)[:,None]);np.add.at(bias,jj,-n*(push*63)[:,None])
 vel+=(desired+bias-vel)*.072;wave=np.maximum(0.,(frame-868-l/54)/24)
 shock=direction/(np.linalg.norm(direction,axis=1)[:,None]+.0001)
 p0=p.copy();p=p+vel/24+(dw/(l[:,None]+.01))*(wave>0)[:,None]*np.exp(-3.7*wave)[:,None]*6.8
 for iteration in range(90):
  p=np.clip(p,lo+radii[:,None],hi-radii[:,None])
  dif=p[:,None,:]-obs[None,:,:2];ln=np.linalg.norm(dif,axis=2);margin=obs[None,:,2]+radii[:,None]+7-ln
  p+=(dif/(ln[:,:,None]+.0001)*np.maximum(0,margin)[:,:,None]).sum(axis=1)
  dif=p[ii]-p[jj];ln=np.linalg.norm(dif,axis=1);gap=required-ln
  if max(gap.max(),margin.max())<.025:break
  sel=gap>0;fix=dif[sel]/ln[sel,None]*gap[sel,None]*.515;np.add.at(p,ii[sel],fix);np.add.at(p,jj[sel],-fix)
 vel=.64*vel+.36*(p-p0)*24
 last=.86*last+.14*(p-p0)*24
 look=np.where((np.linalg.norm(last,axis=1)<15)[:,None],orient,last);yaw=-np.degrees(np.arctan2(look[:,0],look[:,1]))
 if frame>=698:
  frames.append(p.copy());angles.append(yaw);lift.append(np.maximum(0,134*wave-199*wave*wave))
v=np.stack(frames);k=v[1:,ii]-v[1:,jj];j=v[:-1,ii]-v[:-1,jj];d=k-j
h=np.clip(-(j*d).sum(2)/((d*d).sum(2)+1.e-12),0,1);minimum=np.min(np.linalg.norm(j+h[:,:,None]*d,axis=2)-(radii[ii]+radii[jj]))
assert minimum>4,minimum
avg=np.mean(np.linalg.norm(np.diff(v,axis=0),axis=2),axis=0)*24
packed=np.concatenate((v,np.array(lift)[:,:,None]+4.2,np.array(angles)[:,:,None]),2)
out=Path(__file__).resolve().parents[1]/'Source/Relief/WarningPaths.json'
out.write_text(json.dumps({'roles':roles.tolist(),'footprint_cm':146.,'min_clearance_cm':round(float(minimum),3),'size':sizes.tolist(),'rate':np.clip(avg/(sizes*235.),.035,1.13).tolist(),'frames':np.round(packed,3).tolist()},separators=(',',':')))
print('CROWD',count,'continuous clearance, cm',minimum,'mean travel',avg.mean(),flush=True)
