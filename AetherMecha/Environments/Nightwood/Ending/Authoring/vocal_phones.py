"""Decode phone onsets on the isolated sung take; retain the original audio clock."""
from pathlib import Path
import json
import numpy as np
import torch
from scipy.io import wavfile
from transformers import Wav2Vec2ForCTC
from geography import ROOT
store=Path.home()/'.cache/aethermecha/nightwood'
rate,voice=wavfile.read(store/'vocal.wav')
assert rate==16000
x=voice.astype('f4')/32768
dev='cuda' if torch.cuda.is_available() else 'cpu'
model=Wav2Vec2ForCTC.from_pretrained(str(store/'phones'),local_files_only=True).eval().to(dev)
tokens={v:k for k,v in json.loads((store/'phones/vocab.json').read_text()).items()}
events=[]
with torch.inference_mode():
 for core in range(0,len(x),14*rate):
    lo=max(0,core-rate);end=min(len(x),core+14*rate);hi=min(len(x),end+rate)
    clip=torch.from_numpy(x[lo:hi]).to(dev)
    logit=model(((clip-clip.mean())/(clip.std()+1.e-6))[None]).logits[0]
    prob,idx=logit.softmax(-1).max(-1)
    ids=idx.cpu().numpy();p=prob.cpu().numpy()
    for run in np.split(np.arange(len(ids)),np.flatnonzero(np.diff(ids))+1):
        token=ids[run[0]]
        if token<4:continue
        at=(lo+200+320*run[p[run].argmax()])/rate
        if core/rate<=at<end/rate:events.append([round(at,4),tokens[int(token)],round(float(p[run].max()),4)])
(ROOT/'Source/vocal_phones.json').write_text(json.dumps(events,ensure_ascii=False,separators=(',',':')))
print('Vocal phone cues',len(events),[e for e in events if 107<e[0]<115])
