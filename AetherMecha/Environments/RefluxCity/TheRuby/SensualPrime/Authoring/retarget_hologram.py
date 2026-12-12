"""Transfer Unit 03's eight-second dance to Lhaeira, accounting for their opposite rest headings."""
import gzip,json
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as R
S=Path(__file__).resolve().parents[1]/'Source'
r=json.loads((S/'partner_rigs.json').read_text());src=r['Sample4']['bones'];dst=r['Lhaeira']['bones']
take=json.load(gzip.open(S/'Unit03_motion.json.gz','rt'));N=take['N'];out={}
heading=R.from_euler('z',180,degrees=True)
def basis(row):return R.from_quat(row[3:7])
hip='J_Bip_C_Hips';leg='J_Bip_L_Foot'
ratio=(dst[hip][2][2]-dst[leg][2][2])/(src[hip][2][2]-src[leg][2][2])
for f in range(N):
 world={};pos={}
 for n,(parent,ref,wr) in dst.items():
  par=world.get(parent,R.identity());l=np.array(ref[:3]);q=basis(ref)
  if n in take['tracks'] and n.startswith('J_Bip_'):
   sample=take['tracks'][n][f]
   moved=heading*basis(sample)*basis(src[n][2]).inv()*heading.inv()
   q=par.inv()*moved*basis(wr)
   if n==hip:
    pelvis=np.array(wr[:3])+heading.apply(np.array(sample[:3])-src[n][2][:3])*ratio
    l=par.inv().apply(pelvis-pos[parent])/np.array(dst[parent][2][7:10])
  scale=np.array(dst[parent][2][7:10]) if parent in world else np.ones(3)
  pos[n]=pos[parent]+par.apply(l*scale) if parent in world else l
  world[n]=par*q
  raw=q.as_quat();track=out.setdefault(n,[])
  if track and np.dot(track[-1][3:7],raw)<0:raw=-raw
  track.append([*l,*raw,*ref[7:10]])
for n,v in list(out.items()):
 if np.max(np.abs(np.asarray(v)-v[0]))<1.e-5:out[n]=v[:1]
with gzip.open(S/'A_FireDance.json.gz','wt') as w:json.dump({'N':N,'sk':r['Lhaeira']['sk'],'source':'Hologram - Unit 03 / A_f_dancing_affective1','tracks':out},w,separators=(',',':'))
print('RETARGET',N,len(out),round(ratio,4))
