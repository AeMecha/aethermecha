"""The miner who cleared the shutter turns back to wave the last resident inside."""
import gzip,json,math
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as R
D=Path(__file__).resolve().parents[1]/'Source/Relief';sk=json.loads((D/'Harlan.json').read_text());src=json.load(gzip.open(D/'Shift01.json.gz','rt'))['tracks'];tracks={}
for f in range(73):
 a=f/72*math.tau;ws={};base={k:R.from_quat(v[2][3:7]) for k,v in sk.items()}
 for n,(par,local,world) in sk.items():
  raw=src[n][0] if n in src else local;p=ws.get(par,R.identity());q=R.from_quat(raw[3:7]);wr=p*q
  if n in ['Bip01-L-UpperArm','Bip01-L-Forearm']:
   child='Bip01-L-Forearm' if n.endswith('UpperArm') else 'Bip01-L-Hand';vec=np.array(sk[child][2][:3])-world[:3];vec/=np.linalg.norm(vec)
   dest=np.array([.83,.55,.40+.12*math.sin(a)] if n.endswith('UpperArm') else [-.24,.63,.65+.40*math.sin(a-.55)]);dest/=np.linalg.norm(dest)
   v=np.cross(vec,dest);r=R.from_rotvec(v*math.atan2(np.linalg.norm(v),vec@dest)/max(np.linalg.norm(v),.001));wr=r*base[n];q=p.inv()*wr
  if n=='Bip01-Head':wr=R.from_euler('z',7*math.sin(a),degrees=True)*wr;q=p.inv()*wr
  ws[n]=wr
  if n in src:tracks.setdefault(n,[]).append([*raw[:3],*q.as_quat(),*raw[7:]])
with gzip.open(D/'Harlan_signal.json.gz','wt') as o:json.dump({'total':73,'tracks':tracks},o)

