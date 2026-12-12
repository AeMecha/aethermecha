"""Anchor the embedded lyrics to the isolated singer, then fit native mouth shapes."""
from pathlib import Path
import hashlib,json,re
import numpy as np
import torch
from scipy.io import wavfile
from transformers import Wav2Vec2ForCTC


cache=Path.home()/'.cache/aethermecha/jay-dreams'
source=Path(__file__).resolve().parents[1]/'Source'

def word_anchors():
 sr,pcm=wavfile.read(Path('/tmp/rubyprime/speech.wav'));assert sr==16000
 x=pcm.astype('float32')/32768.
 vocab=json.loads((cache/'asr/vocab.json').read_text());blank=vocab['<pad>']
 saved=Path('/tmp/rubyprime')/('letters_'+hashlib.sha256(pcm.tobytes()).hexdigest()[:16]+'.npy')
 count=int(np.ceil(len(x)/320))
 if saved.exists():post=np.load(saved)
 else:
  device='cuda' if torch.cuda.is_available() else 'cpu'
  model=Wav2Vec2ForCTC.from_pretrained(str(cache/'asr')).to(device).eval()
  post=np.zeros((count,len(vocab)),np.float32)
  with torch.inference_mode():
   for start in range(0,count,650):
    left=max(0,start-65);right=min(count,start+715)
    clip=torch.from_numpy(x[left*320:right*320]).to(device)
    clip=(clip-clip.mean())/(clip.std()+1.e-6)
    logits=model(clip[None]).logits[0].log_softmax(-1).cpu().numpy()
    take=np.arange(start,min(start+650,count))
    # Integer indexing covers every 20 ms bin once, including chunk boundaries.
    post[take]=logits[np.minimum(take-left,len(logits)-1)]
  np.save(saved,post)
 words=re.findall("[A-Z']+",(source/'Chuck_words.txt').read_text().upper())
 guide=[(w,None,None,None,None) for w in words]
 greedy=post.argmax(1);rev={v:k for k,v in vocab.items()}
 print('Heard', ''.join(rev[k] for k in greedy[np.r_[True,greedy[1:]!=greedy[:-1]]] if k!=blank).replace('|',' '))
 text='|'.join(words);targets=np.array([vocab[c] for c in text])
 states=np.full(2*len(targets)+1,blank);states[1::2]=targets
 skip=np.zeros(len(states),bool);skip[2:]=(states[2:]!=blank)&(states[2:]!=states[:-2])
 # Character emissions provide the fine timing. Broad independent anchors stop a
 # repeated chorus or a long instrumental from pulling the lyric out of its verse.
 lows=np.full(len(states),-1e4,np.float32);highs=np.full(len(states),1e4,np.float32)
 cursor=0
 for word,start,stop,heard_start,heard_end in guide:
  if start is not None:
   sel=1+2*np.arange(cursor,cursor+len(word));lows[sel]=start-.5;highs[sel]=stop+.48
  if heard_start is not None:
   sel=1+2*np.arange(cursor,cursor+len(word));lows[sel]=heard_start-.32;highs[sel]=heard_end+.20
  cursor+=len(word)+1
 trace=np.zeros((count,len(states)),np.uint8);scores=np.full(len(states),-1e8,dtype=np.float32);scores[0]=0
 for i,row in enumerate(post):
  advance=np.r_[-1e8,scores[:-1]];jump=np.r_[-1e8,-1e8,scores[:-2]];jump[~skip]=-1e8
  best=np.maximum(scores,advance);trace[i]=np.where(jump>best,2,advance>scores)
  outside=np.maximum(0.,np.maximum(lows-i*.020,i*.020-highs))
  scores=np.maximum(jump,best)+row[states]-np.minimum(20.,outside*9);scores-=scores.max()
 j=len(states)-1 if scores[-1]>scores[-2] else len(states)-2
 which=np.zeros(count,np.int32)
 for i in range(count-1,-1,-1):
  which[i]=j;j-=int(trace[i,j])
 assert j==0
 word_times=[];idx=0
 for word in words:
  ids=np.arange(idx,idx+len(word));idx+=len(word)+1
  starts=[];stops=[];strength=[]
  for letter in ids:
   f=np.flatnonzero(which==2*letter+1);assert len(f)
   starts.append(f[0]*.02+.0125);stops.append(f[-1]*.02+.0225)
   strength.append(np.exp(post[f,targets[letter]]).max())
  conf=float(np.mean(strength))
  begin,finish=starts[0],stops[-1]
  heard_start,heard_end=guide[len(word_times)][3:]
  if heard_start is not None:
   # Blend the two independent estimates most strongly for sung notes that
   # do not resemble spoken letter acoustics.
   blend=.76*np.clip((.60-conf)/.55,0,1)
   begin+=(heard_start-begin)*blend;finish+=(heard_end-finish)*blend
  word_times.append([word,round(begin,3),round(max(begin+.04,finish),3),round(conf,3)])
 (source/'word_times.json').write_text(json.dumps(word_times,separators=(',',':')))
 print('WORD ANCHORS',len(words),np.percentile([w[3] for w in word_times],[10,50,90]))

word_anchors()
