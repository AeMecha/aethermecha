"""Cut captured movement at weight changes and fit those landmarks to the drum recording."""
import gzip,json,math,struct,sys
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as R
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
from scipy.io import wavfile
from scipy.signal import find_peaks
from scipy.spatial import ConvexHull
src=Path(__file__).resolve().parents[1]/'Source';sets=src.parents[1]
prev=sets/'DistantSoulUndergrowth/Source';forest=sets/'Nightwood/Source';tunnel=sets/'RefluxCity/DreamsTunnel/Source'
sys.path.insert(0,str(tunnel.parent/'Authoring'))
from ballast import surface
def read(path):return json.loads(path.read_text())
def norm(q):return q/np.maximum(1.e-10,np.linalg.norm(q,axis=-1,keepdims=True))
def smooth(x):
 x=np.clip(x,0,1);return x*x*(3-2*x)
def mix(a,b,w):return a+(b-a)*w[:,None]
def qm(a,b,w):
 b=np.where(np.sum(a*b,axis=1,keepdims=True)<0,-b,b)
 return norm(mix(a,b,w))
def orientation(x,y,z):return R.from_euler('xyz',np.stack(np.broadcast_arrays(x,y,z),axis=1),degrees=True)
tim=read(prev/'timing.json');beats=np.array(tim['beats']);speeds=read(prev/'speeds.json')
sr,wav=wavfile.read('/tmp/distant-soul/drums.wav');sr=float(sr);hop=160
chunks=np.lib.stride_tricks.sliding_window_view(wav.astype(float)/32768,1024)[::hop]
spec=np.log1p(abs(np.fft.rfft(chunks*np.hanning(1024)))*9)
flux=np.maximum(0,np.diff(spec,axis=0,prepend=spec[:1]));acoustic=(np.arange(len(spec))*hop+512)/sr
def hits(band):
 sig=gaussian_filter1d(flux[:,band[0]:band[1]].mean(1),.7);ix=find_peaks(sig,distance=10,prominence=np.quantile(sig,.65))[0]
 return acoustic[ix],np.clip(sig[ix]/np.quantile(sig[ix],.8),.05,2)
kick,kstr=hits((2,13));snare,sstr=hits((14,126))
pulse=beats.copy()
for i,b in enumerate(beats):
 events,strength=(kick,kstr) if i%2==0 else (snare,sstr)
 valid=abs(events-b)<.096
 if np.any(valid):
  pts=events[valid];loud=strength[valid];j=np.argmin(abs(pts-b)-.022*loud)
  pulse[i]=b+.82*(pts[j]-b)
assert np.all(np.diff(pulse)>.09)
src_data=read(forest/'cast_motion.json');srcref=src_data['source']
takes=json.load(gzip.open(src/'dance_takes.json.gz','rt'))
# Each numbered frame is a measured downstroke in the donor pelvis. The first/last
# guards allow a new phrase to anticipate a cut and the old one to settle through it.
patterns={
 'pocket':('m_dancing_cool0',[13,31,45,61,86,103,121],[0,1.5,2.5,4,6,7,8]),
 'rock':('m_dancing_cool1',[41,81,121,162,209],[0,3,6,9,12]),
 'break':('m_dancing_aggressive1',[17,30,59,76,104],[0,1,4,5.5,8]),
 'release':('m_dancing_cool0',[121,161,201,235],[0,3,6,8]),
 'circle':('f_dancing_cool0',[27,59,88,117,146,178,209],[0,2,4,6,8,10,12]),
 'turn':('f_dancing_cool1',[26,52,89,119,150,178,210],[0,2,4,6,8,10,12]),
 'reach':('f_dancing_affective1',[34,72,112,170],[0,4,8,12]),
 'float':('f_dancing_affective0',[38,64,122,151,188,233],[0,2,7,9,12,16])}
forest_lane=np.array(read(prev/'trail.json'));tun_lane=read(tunnel/'journey.json')
def make(who):
 F=who=='Lhaeira';speed=speeds[who]
 ref=src_data['target'] if F else read(tunnel/'joints.json')['ref'];basefile=prev/'Trail.motion.gz' if F else tunnel/'performance.bin.gz'
 with gzip.open(basefile,'rb') as f:
  hdr=json.loads(f.read(struct.unpack('<I',f.read(4))[0]));N=hdr['frames'];old={k:np.frombuffer(f.read(N*28),'<f4').reshape(N,7).copy() for k in hdr['bones']}
 t=np.arange(N)/30/speed;phase=PchipInterpolator(pulse,np.arange(len(pulse)),extrapolate=True)(np.minimum(t,tim['duration']))
 indices=np.arange(len(forest_lane))/24
 if F:
  x,y,z,yaw,walking=(np.interp(t,indices,v) for v in forest_lane.T)
  hulls={k:np.array(v) for k,v in read(forest/'boot_contacts.json')['local_vertices'].items()}
 else:
  tt=np.arange(len(tun_lane['y']))/24/speed;y=np.interp(t,tt,tun_lane['y']);x=28*np.sin(y/1775)+10*np.sin(y/714);z=0*t;yaw=0*t;walking=np.interp(t,tt,tun_lane['walk'])
  hulls={}
  for side,pts in read(tunnel/'boot_geometry.json').items():
   k='J_Bip_'+side+'_Foot';points=np.unique(pts,axis=0);points=points[ConvexHull(points).vertices]
   hulls[k]=R.from_quat(ref[k][2][3:]).inv().apply(points-ref[k][2][:3])
 phrases=read(prev/'phrases.json');voice=0*t
 for line in phrases:
  if line['singer'] in ('Both',who):voice=np.maximum(voice,smooth((t-line['begin']+.48)/.58)*smooth((line['end']+.75-t)/.72))
 energy=np.interp(t,np.arange(len(tim['energy']))/24,gaussian_filter1d(tim['energy'],26));energy=np.clip((energy-np.quantile(energy,.12))/(np.quantile(energy,.88)-np.quantile(energy,.12)),0,1)
 envelope=np.interp(t,[0,8,18,48,66,108,136,145,160,198,208,216,225,258,267,277,295,303,307,319,400],[.30,.58,.76,.76,.69,.67,.72,.90,.82,.75,.59,.66,.99,.99,.86,.56,.43,.21,.035,.025,.025])
 weight=np.clip(envelope*(.73+.27*energy)*(1.-.16*voice),0,.98)
 body={k:np.zeros_like(a,dtype=float) for k,a in old.items() if k in srcref and k in next(iter(takes.values()))}
 tot=np.zeros(N);seq=[];beat=-2 if F else 0;idx=0
 while beat<phase[-1]+2:
  sec=float(np.interp(beat,np.arange(len(pulse)),pulse))
  if F:
   options=('reach','float','turn','reach') if sec<62 or 105<sec<138 or sec>273 else ('circle','reach','turn','float')
   if 216<sec<268:options=('turn','reach','circle','turn')
  else:
   options=('pocket','rock','release','pocket') if sec<64 or 140<sec<200 else ('rock','pocket','release','rock')
   if 216<sec<272:options=('break','pocket','break','release')
  label=options[idx%len(options)];move,frames,beats_local=patterns[label];end=beat+beats_local[-1]
  overlap=.88 if label=='break' else 1.12
  ids=np.flatnonzero((phase>=beat-overlap)&(phase<=end+overlap))
  if len(ids):
   clock=phase[ids]-beat
   fit=PchipInterpolator(beats_local,frames)
   f=fit(np.clip(clock,0,beats_local[-1]))
   f+=np.minimum(clock,0)*fit.derivative()(0)+np.maximum(clock-beats_local[-1],0)*fit.derivative()(beats_local[-1])
   a0=np.array(takes[move]['J_Bip_C_Hips'])
   f=np.clip(f,0,len(a0)-1.00002);j=f.astype(int);s=f-j
   window=smooth((clock+overlap)/(2*overlap))*smooth((beats_local[-1]+overlap-clock)/(2*overlap))
   if idx==0:window=np.where(clock<0,1.,window)
   newweight=window/(tot[ids]+window+1e-12)
   for k in body:
    a=np.asarray(takes[move][k]);pos=mix(a[j,:3],a[j+1,:3],s);rot=qm(a[j,3:],a[j+1,3:],s)
    body[k][ids,:3]=mix(body[k][ids,:3],pos,newweight);body[k][ids,3:]=qm(body[k][ids,3:],rot,newweight)
   tot[ids]+=window;seq.append([round(sec,3),label,beat,end])
  beat=end;idx+=1
 basis=R.from_euler('z',180,degrees=True);local={k:a.copy().astype(float) for k,a in old.items()};world={}
 def fk(k):
  if k not in world:
   parent,rest,bind=ref[k]
   if parent not in ref:world[k]=np.tile(bind[:3],(N,1)),R.from_quat(np.tile(bind[3:],(N,1)))
   else:
    pp,pr=fk(parent);row=local.get(k)
    if row is None:row=np.tile(rest,(N,1))
    world[k]=pp+pr.apply(row[:,:3]*100),pr*R.from_quat(row[:,3:])
  return world[k]
 def bindrot(k):return R.from_quat(ref[k][2][3:])
 # Nearby upper-body phrasing survives on a travelling step, while the moving boots
 # follow the previously staged route exactly. Speech, blinks and gaze stay on the sound clock.
 for k,a in body.items():
  spar,srest,_=srcref[k];parent,rest,_=ref[k]
  tr=bindrot(parent).inv()*basis*R.from_quat(srcref[spar][2][3:])
  rot=tr*(R.from_quat(a[:,3:])*R.from_quat(srest[3:]).inv())*tr.inv()*R.from_quat(rest[3:])
  lower=any(b in k for b in ('Leg','Foot','Toe','Hips'))
  w=weight*(1.-(1. if lower else .72)*walking)
  if k.endswith(('Neck','Head')):w*=.52-.18*voice
  if any(b in k for b in ('Thumb','Index','Middle','Ring','Little')):w*=.65
  local[k][:,3:]=qm(old[k][:,3:],rot.as_quat(),w)
  if k.endswith('_Hips'):
   target=np.tile(rest[:3],(N,1))+tr.apply(a[:,:3]-srest[:3])
   local[k][:,:3]=mix(old[k][:,:3],target,w)
 # Add a restrained rib compression at low drum strikes, and a delayed response
 # from opposite shoulders on the snare. These are smooth impulses over the capture.
 def accents(at,strength,lag,width):
  v=0*t
  for sec,amp in zip(at,strength):
   ix=np.flatnonzero(abs(t-sec-lag)<width*3)
   v[ix]+=min(1.35,amp)*np.exp(-.5*((t[ix]-sec-lag)/width)**2)
  return np.minimum(v,1.6)
 low=accents(kick,kstr,.040,.089);snap=accents(snare,sstr,.085,.108);side=np.sin(np.pi*phase/2+.7)
 for key,xx,yy,zz in [('J_Bip_C_Chest',-1.75*low,1.7*snap*side,.9*snap*side),('J_Bip_L_Shoulder',.7*snap*side,-2.0*snap,1.7*snap*side),('J_Bip_R_Shoulder',-.7*snap*side,2.0*snap,-1.7*snap*side)]:
  amt=weight*(1-.6*walking);par=bindrot(ref[key][0]);add=par.inv()*orientation(xx*amt,yy*amt,zz*amt)*par
  local[key][:,3:]=(add*R.from_quat(local[key][:,3:])).as_quat()
 def ground(X,Y):
  if not F:return np.maximum(-.05,surface(X*.01,Y*.01))
  X=X/100;Y=-Y/100
  return 100*np.clip((np.hypot(X,Y)-2.2)/5,0,1)*(.26*np.sin(.53*X+.27*Y)+.21*np.cos(.48*Y-.17*X)+.09*np.sin(1.13*X-.32*Y))-.5
 facing=R.from_euler('z',yaw[:,None],degrees=True)
 def sole(k):
  p,r=fk(k);verts=np.einsum('nij,pj->npi',(facing*r).as_matrix(),hulls[k])+facing.apply(p)[:,None,:]
  return (verts[:,:,2]+z[:,None]-ground(x[:,None]+verts[:,:,0],y[:,None]+verts[:,:,1])).min(1)
 def settle():
  gap=np.minimum.reduce([sole(k) for k in hulls]);hip='J_Bip_C_Hips';delta=-(gap+.16)*(1-walking)
  local[hip][:,:3]+=bindrot(ref[hip][0]).inv().apply(np.c_[0*t,0*t,delta])*.01;world.clear()
 settle()
 # A low, weight-bearing foot has a stable horizontal contact until toe-off.
 for k in hulls:
  p,ank=fk(k);p=p.copy();target=p.copy();gap=sole(k);stance=(gap<2.3)&(walking<.08)&(weight>.31)
  for a,b in zip(np.flatnonzero(np.diff(stance.astype(int),prepend=0)==1),np.flatnonzero(np.diff(stance.astype(int),append=0)==-1)+1):
   if b-a<6:continue
   xy=p[a:b,:2];anchor=np.median(xy,axis=0);d=anchor-xy;d*=np.minimum(1.,6./np.maximum(.01,np.linalg.norm(d,axis=1)))[:,None]
   ids=np.arange(b-a);target[a:b,:2]+=d*(smooth(ids/4)*smooth((b-a-1-ids)/4))[:,None]
  thigh,knee=k.replace('Foot','UpperLeg'),k.replace('Foot','LowerLeg');hip=fk(thigh)[0];mid=fk(knee)[0];direction=norm(target-hip)
  l1=np.linalg.norm(ref[knee][1][:3])*100;l2=np.linalg.norm(ref[k][1][:3])*100;dist=np.clip(np.linalg.norm(target-hip,axis=1),abs(l1-l2)+.005,l1+l2-.005);along=(l1*l1-l2*l2+dist*dist)/(2*dist)
  pole=(mid-hip)-direction*np.sum((mid-hip)*direction,axis=1)[:,None];joint=hip+direction*along[:,None]+norm(pole)*np.sqrt(np.maximum(0,l1*l1-along*along))[:,None]
  active=np.linalg.norm(target[:,:2]-p[:,:2],axis=1)>.001
  for bone,child,goal in [(thigh,knee,joint),(knee,k,target)]:
   bpos,br=fk(bone);vec=norm(fk(child)[0]-bpos);desired=norm(goal-bpos);q=norm(np.c_[np.cross(vec,desired),1+np.sum(vec*desired,axis=1)])
   rot=(fk(ref[bone][0])[1].inv()*R.from_quat(q)*br).as_quat();local[bone][active,3:]=rot[active];world.clear()
  local[k][active,3:]=(fk(knee)[1].inv()*ank).as_quat()[active];world.clear()
 settle()
 head='J_Bip_C_Head';hp,hr=fk(head);ts=np.arange(math.ceil(tim['duration']*24)+3)/24
 headpos=np.stack([np.interp(ts,t,v) for v in hp.T],1);(src/(who+'-head.json')).write_text(json.dumps(headpos.round(4).tolist(),separators=(',',':')))
 if F:
  q=(hr*bindrot(head).inv()).as_quat();q*=np.where(q[:,3]<0,-1,1)[:,None];(src/'head.f32').write_bytes(q.astype('<f4').tobytes())
 with gzip.open(src/(who+'.motion.gz'),'wb',compresslevel=3) as f:
  buf=json.dumps(hdr).encode();f.write(struct.pack('<I',len(buf))+buf)
  for k in hdr['bones']:
   assert np.isfinite(local[k]).all();f.write(local[k].astype('<f4').tobytes())
 print(who,'phrases',len(seq),'max stationary support error cm',np.abs((np.minimum.reduce([sole(k) for k in hulls])+.16)[walking<.001]).max(),flush=True)
 return seq
score={who:make(who) for who in ('Jay','Lhaeira')};(src/'phrasing.json').write_text(json.dumps(score,indent=1))
