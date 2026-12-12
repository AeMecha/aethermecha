"""Word/phone alignment of the printed duet against the two registers of the isolated vocal."""
import sys,json,re
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter1d
src=Path(__file__).resolve().parents[1]/'Source';sets=src.parents[1]
sys.path.insert(0,str(sets/'RefluxCity/DreamsTunnel/Authoring'))
import align_voice,vocal_phones,sung_mouth
old=json.loads((sets/'DistantSoul/Source/phrases.json').read_text())
rows=[]
for i,p in enumerate(old[:46]):
 role='Both' if i in (2,6,7,29,31,33,34,35,36) else 'Lhaeira' if i in (20,30,32,38,40) else p['singer']
 a,b=p['begin'],p['end']; lyric=p['text']
 if i==8:a,b=106.65,113.8
 if i==20:lyric='AND DREAM OF FINDING YOU TONIGHT';a,b=175.90,181.5
 if i==28:b=219.2
 if i==29:a,b=224.5,229.3
 if i==33:
  rows.append((role,"IF YOU'RE A DREAM",a,240.12));role,lyric,a='Lhaeira',"DON'T DISAPPEAR",240.15
 if i==34:
  rows.append((role,"IF I'M A DREAM",a,243.35));role,lyric,a='Lhaeira',"THEN HOLD ME NEAR",243.35
 if i==36:b=252.3
 rows.append((role,lyric,a,b))
 if i==36:rows.append(('Lhaeira','SLEEPING DREAM',252.52,257.55))
guide=[[w,a,b,None,None] for _,line,a,b in rows for w in line.split()]
(src/'sung_guide.json').write_text(json.dumps(guide))
tmp=Path('/tmp/ds-undergrowth')
align_voice.source=src
def fit(cache):
 align_voice.cache=cache;align_voice.word_anchors()
 return json.loads((src/'word_times.json').read_text())
normal=fit(Path('/tmp/distant-soul'));low=fit(tmp/'low')
words=[];phrases=[];idx=0
for role,line,a,b in rows:
 chosen=[]
 for token in line.split():
  n,l=normal[idx],low[idx];idx+=1
  w=0 if role=='Jay' else np.clip(.46+2.1*(l[3]-n[3]),.04,.96)
  start=np.clip(n[1]+(l[1]-n[1])*w,a-.26,b-.05)
  finish=np.clip(n[2]+(l[2]-n[2])*w,start+.045,b+.22)
  chosen.append([token,round(float(start),3),round(float(finish),3),max(n[3],l[3]) if w>.04 else n[3]])
 if line=='SLEEPING DREAM':chosen[-1][2]=257.35
 words.extend(chosen);phrases.append(dict(singer=role,text=line,begin=chosen[0][1],end=chosen[-1][2]))
(src/'word_times.json').write_text(json.dumps(words));(src/'phrases.json').write_text(json.dumps(phrases,indent=1))
vocal_phones.cache=Path('/tmp/distant-soul');pcm,sr,vocab,normal=vocal_phones.evidence()
vocal_phones.cache=tmp/'low';_,_,_,low=vocal_phones.evidence();post=normal.copy()
for r,_,a,b in rows:
 if r=='Jay':continue
 sl=slice(max(0,int(a*100)-20),min(len(post),int(b*100)+25))
 mix=.70 if r=='Lhaeira' else .28
 post[sl]=normal[sl]*(1-mix)+low[sl]*mix
sung_mouth.evidence=lambda:(pcm,sr,vocab,post);sung_mouth.source=src
(src/'face_curves.json').write_text('{}');sung_mouth.refine()
