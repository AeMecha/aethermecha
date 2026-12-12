"""Fit the early search line to its original recorded phonemes, on the tunnel frame clock."""
from pathlib import Path
import json,sys,subprocess
import torch
import numpy as np
from scipy.ndimage import gaussian_filter1d
from transformers import Wav2Vec2ForCTC

src=Path(__file__).resolve().parents[1]/'Source'
model_dir=Path(sys.argv[1]).expanduser()
signal=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(src/'Spyder_Dialogue.wav'),'-ac','1','-ar','16000','-f','f32le','-']),'<f4')
torch.set_num_threads(4)
net=Wav2Vec2ForCTC.from_pretrained(model_dir).eval()
with torch.inference_mode():
    data=torch.tensor((signal-signal.mean())/(signal.std()+1e-7))[None,:]
    probs=net(data).logits.softmax(-1)[0].numpy()
vocab=json.loads((model_dir/'vocab.json').read_text())
shapes=np.zeros((len(vocab),5))
def pose(phones,*values):
    for ph in phones.split():shapes[vocab[ph]]=values
pose('AA AE AH AY AW',.86,.05,0,.12,0)
pose('EH EY',.35,.09,0,.69,0)
pose('IY IH Y',.10,.78,0,.12,0)
pose('AO OW OY',.22,0,.05,0,.77)
pose('UW UH W',.05,0,.84,0,.12)
pose('ER R',.23,.03,.29,.05,.15)
pose('F V TH DH',.07,.24,0,.14,0)
pose('N T D L S Z',.12,.38,0,.08,0)
pose('SH ZH JH CH',.16,.11,.30,.03,.12)
pose('G K NG HH',.28,.04,.01,.16,0)
# Preserve the silence and the closed lips of M/B/P between open syllables.
rates=net.config.conv_stride
dt=np.prod(rates)/16000
clock=np.arange(len(probs))*dt+.0125
rms=np.array([np.sqrt(np.mean(signal[max(0,int((t-.022)*16000)):min(len(signal),int((t+.023)*16000))]**2)) for t in clock])
env=np.clip((rms-.0018)/max(.001,np.percentile(rms,76)-.0018),0,1)**.48
shape=gaussian_filter1d(probs@shapes,max(.65,.019/dt),axis=0,mode='nearest')
weights=shape*(.65+.35*env[:,None])*np.minimum(1,env[:,None]*8)
t=(np.arange(495)-194)/24+.016
curves=np.column_stack([np.interp(t,clock,col,left=0,right=0) for col in weights.T])
(src/'SearchVisemes.json').write_text(json.dumps(dict(fps=24,targets=list('AIUEO'),weights=curves.round(6).tolist()),separators=(',',':')))
print('Aligned',len(signal)/16000,'seconds,',dt,'seconds per phone sample. Peaks',curves.max(axis=0))
