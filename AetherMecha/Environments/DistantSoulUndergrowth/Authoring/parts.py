"""Split the facial performance between the leads and prepare their clearing two-shot."""
import json,gzip,struct
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.ndimage import gaussian_filter1d
import sys
base=Path(__file__).resolve().parents[1];src=base/'Source';tunnel=base.parent/'RefluxCity/DreamsTunnel'
sys.path.insert(0,str(tunnel/'Authoring'))
from sung_mouth import simplify
score=json.loads((src/'phrases.json').read_text());curves=json.loads((src/'face_curves.json').read_text());tim=json.loads((src/'timing.json').read_text())
def smooth(v):
 v=np.clip(v,0,1);return v*v*(3-2*v)
t=np.arange(0,tim['duration']+.02,1/60)
speeds={}
for who,world in [('Jay',tunnel),('Lhaeira',base.parent/'Nightwood')]:
 previous=json.loads((world/'Source/timing.json').read_text())
 speed=tim['bpm']/previous['bpm'];speeds[who]=speed
 active=np.zeros(len(t))
 sr,stem=wavfile.read('/tmp/distant-soul/vocal.wav')
 hop=160;chunks=stem[:len(stem)//hop*hop].astype(float).reshape(-1,hop)/32768.
 db=10*np.log10(1e-10+gaussian_filter1d(np.mean(chunks**2,axis=1),3.6))
 amplitude=smooth((np.interp(t,np.arange(len(db))*.01,db)+51)/27)
 for phrase in score:
  if phrase['singer'] not in (who,'Both'):continue
  begin,finish=phrase['begin'],phrase['end']
  if who=='Jay' and phrase['text']=='THE WAKING LIFE AND SLEEPING DREAM':finish=251.15
  active=np.maximum(active,smooth((t-begin+.105)/.09)*smooth((finish+.14-t)/.14))
 keys={}
 for name,(ts,vs) in curves.items():
  value=np.interp(t,ts,vs)*active*(1.02 if who=='Lhaeira' else .99)
  if who=='Lhaeira':
   intro=smooth((65.8-t)/1.2)*amplitude
   long_note=smooth((t-253.70)/.33)*smooth((257.55-t)/.34)*amplitude
   if name.endswith(('_A','_I','_E','_O')):
    value=np.maximum(value,intro*{'_A':.25,'_I':.025,'_E':.075,'_O':.21}[name[-2:]])
    value=value*(1.-long_note)+long_note*{'_A':.19,'_I':.48,'_E':.16,'_O':0}[name[-2:]]
   value=np.clip(value,0,1)
  keys[name]=simplify(t*speed,value)
 (src/(who+'-mouth.json')).write_text(json.dumps(keys,separators=(',',':')))
 if who=='Jay':
  # During the duet Jay plants his feet and holds Lhaeira's gaze. Use a quiet
  # section of his own captured gesture, with his actual sung vowels on top.
  block_t=np.arange(0,48.01,1/30)
  source_t=222.6+4.6*np.sin(block_t*.14)+1.1*np.sin(block_t*.31)
  keyed={k:simplify(block_t,np.interp((block_t+219)*speed,*v)) for k,v in keys.items()}
  original=json.loads((world/'Source/face_curves.json').read_text())
  for k,(ts,vs) in original.items():
   if 'EYE' in k or 'BRW' in k:keyed[k]=simplify(block_t,np.interp(block_t+219,ts,vs))
  with gzip.open(world/'Source/performance.bin.gz','rb') as f,gzip.open(src/'Glade.motion.gz','wb') as out:
   old=json.loads(f.read(struct.unpack('<I',f.read(4))[0]));h=json.dumps(dict(frames=len(block_t),bones=old['bones'],curves=keyed)).encode()
   out.write(struct.pack('<I',len(h)));out.write(h)
   for bone in old['bones']:
    arr=np.frombuffer(f.read(old['frames']*28),'<f4').reshape(-1,7)
    z=source_t*old['fps'];i=z.astype(int);q=z[:,None]-i[:,None]
    l,r=arr[i],arr[i+1].copy();r[np.sum(l[:,3:]*r[:,3:],axis=1)<0,3:]*=-1
    row=l+(r-l)*q;row[:,3:]/=np.linalg.norm(row[:,3:],axis=1,keepdims=True)
    out.write(row.astype('<f4').tobytes())
(src/'speeds.json').write_text(json.dumps(speeds))
