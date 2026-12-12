"""Align sung pronunciations to the vocal and animate Jay's six native mouth targets."""
import json
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter1d
from vocal_phones import evidence

source=Path(__file__).resolve().parents[1]/'Source'
lexicon=Path('/mnt/MECHA/Applications/Rhubarb-Lip-Sync-1.14.0-Linux/res/sphinx/cmudict-en-us.dict')
# Each column directly drives Jay's native A, I, U, E, O, and closed-lip sculpt.
neutral=np.zeros(6)
shapes={
 'AA':(.95,.01,0,.04,0,0),'AE':(.69,.03,0,.28,0,0),
 'AH':(.61,.02,0,.13,.08,0),'AO':(.25,0,.02,0,.73,0),
 'EH':(.29,.06,0,.65,0,0),'ER':(.17,.04,.15,.07,.30,0),
 'IH':(.11,.59,.01,.24,0,0),'IY':(.07,.82,0,.11,0,0),
 'UH':(.12,0,.50,0,.28,0),'UW':(.04,0,.86,0,.10,0),
 'M':(0,0,0,0,0,1),'B':(0,0,0,0,0,1),'P':(0,0,0,0,0,1),
 'F':(.035,.28,0,.09,0,.20),'V':(.035,.28,0,.09,0,.18),
 'W':(.015,0,.80,0,.09,0),'R':(.07,0,.28,.02,.18,0),'Y':(.07,.55,0,.12,0,0),
 'L':(.19,.19,0,.20,0,0),'TH':(.09,.23,0,.17,0,0),'DH':(.09,.23,0,.15,0,0),
 'S':(.035,.38,0,.04,0,.08),'Z':(.05,.35,0,.07,0,.05),'SH':(.09,.06,.24,.04,.10,0),
 'ZH':(.10,.06,.23,.04,.08,0),'CH':(.11,.065,.20,.10,.09,0),'JH':(.15,.06,.14,.14,.09,0),
 'T':(.07,.23,0,.09,0,.05),'D':(.10,.18,0,.10,0,0),'N':(.08,.17,0,.10,0,0),
 'K':(.22,.08,0,.10,.05,0),'G':(.24,.07,0,.08,.07,0),'NG':(.16,.06,0,.07,.08,0),
 'HH':(.19,.05,0,.07,.03,0)
}
diphthongs={'AY':('AA','IY'),'AW':('AA','UW'),'EY':('EH','IY'),'OW':('AO','UW'),'OY':('AO','IY')}
voiced=set('AA AE AH AO EH ER IH IY UH UW'.split())|set(diphthongs)
groups=[('P','B','M'),('F','V'),('S','Z'),('SH','ZH','CH','JH'),('T','D','N'),('K','G','NG'),
        ('TH','DH'),('EH','AE','EY'),('IH','IY','Y'),('AA','AH','AE'),('OW','AO','AW'),('UW','UH','W'),('ER','R')]
def smoothstep(x):
 x=np.clip(x,0,1);return x*x*(3-2*x)
def alignment(p,vocab,words,rms):
 lookup={k:v for k,*v in (l.split() for l in lexicon.read_text().splitlines() if l.strip())}
 lookup['unsettles']=['AH','N','S','EH','T','AH','L','Z']
 phones=['[SIL]'];owners=[-1];bounds=[(-999.,words[0][1]+.5)]
 labels=[0];core=np.zeros(len(p),np.float32);own_lo=[-1.e4];own_hi=[1.e4]
 for i,(word,start,finish,confidence) in enumerate(words):
  spoken=lookup[word.lower()]
  if word=='THE' and i+1<len(words) and lookup[words[i+1][0].lower()][0] not in voiced: spoken=['DH','AH']
  slack=.32+.38*(1.-confidence)
  # Speech recognizers tend to label sustained singing as silence. Use the
  # aligned word and vocal level to retain its vowel through these stretches.
  duration=np.clip(finish-start,.11,1.9)
  weights=np.array([3.6 if ph in voiced else 1. for ph in spoken])
  bounds_in_word=start+np.r_[0,np.cumsum(weights/weights.sum()*duration)]
  onset=max(0,round(100*(start+.018)));end=min(len(core),round(100*(start+duration-.015)))
  if end>onset:core[onset:end]=1.
  for n,ph in enumerate(spoken):
   minimum=6 if ph in diphthongs else 5 if ph in voiced else 3 if ph in ('M','B','P','F','V','W') else 2
   occurrence=labels[-1]+1
   for _ in range(minimum):
    phones.append(ph);owners.append(i);bounds.append((start-slack,finish+slack+.35));labels.append(occurrence)
    own_lo.append(bounds_in_word[n]-.072);own_hi.append(bounds_in_word[n+1]+.075)
  next_start=words[i+1][1] if i+1<len(words) else 999.
  phones.append('[SIL]');owners.append(-1);bounds.append((max(start-.20,finish-.57),next_start+.35));labels.append(labels[-1]+1);own_lo.append(-1e4);own_hi.append(1e4)
 ids=np.array([vocab[ph] for ph in phones]);low,high=np.array(bounds,np.float32).T
 # Acoustic alternatives accommodate softened stops, rhotic vowels and elongated sung diphthongs.
 q=p.copy()
 for group in groups:
  idx=[vocab[a] for a in group]
  q[:,idx]=np.maximum(q[:,idx],p[:,idx].max(1)[:,None]*.29)
 for ph,(a,b) in diphthongs.items():
  q[:,vocab[ph]]=np.maximum(q[:,vocab[ph]],.77*p[:,[vocab[a],vocab[b]]].max(1))
 strength=smoothstep((rms+41)/18)*gaussian_filter1d(core,2)
 missing=p[:,0]*strength
 for ph in voiced:q[:,vocab[ph]]=np.maximum(q[:,vocab[ph]],.33*missing)
 logp=np.log(.002+q)
 # An unvoiced or instrumental interval may consume arbitrarily many frames.
 logp[:,vocab['[SIL]']]=np.log(.01+np.maximum(p[:,0],.86*(1.-smoothstep((rms+52)/18))))
 logp[:,vocab['[SIL]']]-=3.0*strength
 own_lo=np.asarray(own_lo,np.float32);own_hi=np.asarray(own_hi,np.float32)
 orphan=np.full((len(p),len(ids)),0,dtype=np.uint8)
 state=np.full(len(ids),-1e8,dtype=np.float32);state[0]=0
 skip=np.zeros(len(ids),bool);skip[2:]=ids[1:-1]==vocab['[SIL]']
 for k in range(len(p)):
  a=np.empty_like(state);a[0]=-1e8;a[1:]=state[:-1]-.52
  b=np.full_like(state,-1e8);b[2:]=state[:-2]-.59
  b[~skip]=-1e8
  go=(a>state);best=np.maximum(a,state);jump=(b>best)
  orphan[k]=np.where(jump,2,go)
  outside=np.maximum(0.,np.maximum(low-k*.01,k*.01-high))
  misplaced=np.maximum(0.,np.maximum(own_lo-k*.01,k*.01-own_hi))
  state=np.maximum(b,best)+logp[k,ids]-np.minimum(16.,outside*5.)-np.minimum(5.,misplaced*(3.1+4.5*p[k,0]))
  state-=state.max()
 j=len(ids)-1;order=np.zeros(len(p),np.int32)
 for k in range(len(p)-1,-1,-1):
  order[k]=j;j-=int(orphan[k,j])
 assert j==0
 edges=np.flatnonzero(np.r_[True,np.diff(np.asarray(labels)[order])!=0,True])
 return [(a,b,phones[order[a]],owners[order[a]]) for a,b in zip(edges,edges[1:])]
def simplify(time,values,err=.008):
 keep={0,len(values)-1};todo=[(0,len(values)-1)]
 while todo:
  a,b=todo.pop()
  if b-a<2:continue
  dif=abs(values[a+1:b]-np.linspace(values[a],values[b],b-a+1)[1:-1])
  n=dif.argmax()
  if dif[n]>err:
   i=a+1+int(n);keep.add(i);todo.extend([(a,i),(i,b)])
 ii=np.array(sorted(keep))
 return [time[ii].round(5).tolist(),values[ii].round(4).tolist()]
def refine():
 x,sr,vocab,post=evidence();n=len(post)
 mean_square=np.mean(np.pad(x*x,(0,n*160-len(x))).reshape(n,160),axis=1)
 rms=10*np.log10(1e-10+gaussian_filter1d(mean_square,2.2))
 words=json.loads((source/'word_times.json').read_text())
 spans=alignment(post,vocab,words,rms)
 duration=len(x)/sr;t=np.arange(n)*.01
 raw=np.zeros((n,6));closures=np.zeros(n);singing=np.zeros(n)
 word_stats=[];silence=[]
 for a,b,ph,owner in spans:
  if ph=='[SIL]':
   silence.append((a,b));continue
  # Aim the onset ahead of its sound. Keep the vowel core through the note.
  if ph in diphthongs:
   start,end=diphthongs[ph]
   tail=min(.155,max(.035,(b-a)*.01*.48))
   w=smoothstep((np.arange(a,b)-(b-1-tail*100))/(tail*100))[:,None]
   raw[a:b]=np.array(shapes[start])*(1-w)+np.array(shapes[end])*w
  else:raw[a:b]=shapes[ph]
  if ph in voiced:singing[a:b]=1
  if ph in ('P','B','M'):
   # Closing precedes release. Guarantee the lips meet in at least one movie frame.
   close_start=max(0,min(a-1,b-6));closures[close_start:b]=1.
  word_stats.append([owner,ph,round(a*.01,2),round(b*.01,2)])
 # Opening harmonies and improvised tails have no written lyric. Use the vocal itself there.
 expressive=np.zeros((len(vocab),6))
 for label,i in vocab.items():
  if label in shapes:expressive[i]=shapes[label]
  if label in diphthongs:expressive[i]=shapes[diphthongs[label][0]]
 for a,b in silence:
  if b-a<17:continue
  prob=post[a:b];strength=smoothstep((1-prob[:,0]-.27)/.50)*smoothstep((rms[a:b]+43)/17)
  if a>0 and b<n:
   strength*=smoothstep((np.arange(b-a)+1)/6)*smoothstep((b-a-np.arange(b-a))/6)
  raw[a:b]=(prob@expressive)/np.maximum(.12,1-prob[:,0,None])*strength[:,None]
  singing[a:b]=prob[:,[vocab[v] for v in voiced]].sum(1)*strength
 # The vocal stem sets both global projection and each syllable's local emphasis.
 # Separate the slower phrase energy from the syllabic envelope so vibrato doesn't chatter.
 long=gaussian_filter1d(rms,36);local=gaussian_filter1d(rms,3)
 strength=np.clip(.38+.61*smoothstep((local+39)/24)+.12*np.clip((local-long)/8,-1,1),.22,1.08)
 active=smoothstep((local+58)/20)
 raw[:,:5]*=(strength*active)[:,None]
 # Strong singing drops the jaw even on narrower vowels, without erasing their rounding.
 raw[:,0]+=.16*smoothstep((local+25)/13)*singing*(1-raw[:,0])
 raw=gaussian_filter1d(raw,2.1,axis=0,mode='nearest')
 seal=gaussian_filter1d(closures,.95)
 raw[:,:5]*=(1.-seal)[:,None];raw[:,5]=np.maximum(raw[:,5],seal)
 raw[:,:5]/=np.maximum(1.,raw[:,:5].sum(1)/1.05)[:,None]
 curves=json.loads((source/'face_curves.json').read_text())
 display=np.arange(int(np.ceil(duration*60))+1)/60
 for i,label in enumerate(['A','I','U','E','O','Close']):
  values=np.interp(display+.020,t,np.clip(raw[:,i],0,1))
  curves['Fcl_MTH_'+label]=simplify(display,values)
 (source/'face_curves.json').write_text(json.dumps(curves,separators=(',',':')))
 (source/'sung_phones.json').write_text(json.dumps({'words':[w[0] for w in words],'phones':word_stats},separators=(',',':')))
 print('SUNG PERFORMANCE',len(words),'words',len(word_stats),'phones',sum(ph in ('P','B','M') for _,ph,_,_ in word_stats),'lip closures')
if __name__=='__main__':refine()
