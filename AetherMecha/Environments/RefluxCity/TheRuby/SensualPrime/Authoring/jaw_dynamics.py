"""Preserve lip closures while articulating loud, voiced syllables within broad C and B cues."""
from pathlib import Path
import json
import numpy as np
from scipy.io import wavfile
from scipy import signal, ndimage
S=Path(__file__).resolve().parents[1]/'Source'
rate,x=wavfile.read(S/'Chuck_PA.wav');x=x.mean(axis=1)/32768.
sr=12000;x=signal.resample_poly(x,sr,rate)
sos=signal.butter(3,[150,1700],btype='bandpass',fs=sr,output='sos')
v=signal.sosfiltfilt(sos,x)
words=json.loads((S/'word_times.json').read_text())
phones=json.loads((S/'Chuck_phones.json').read_text())['mouthCues']
centers=np.arange(0,len(x)/sr,1/48);loud=[];tonal=[]
for t in centers:
    a=max(0,round((t-.022)*sr));b=min(len(x),round((t+.022)*sr));y=v[a:b].copy()
    y*=np.hanning(len(y));e=np.dot(y,y)
    loud.append(np.sqrt(e/(len(y)*.375)))
    cov=signal.correlate(y,y,mode='full',method='fft')[len(y)-1:]
    tonal.append(max(cov[30:160])/max(e,1e-8))
loud=np.asarray(loud);level=np.clip((loud-np.percentile(loud,23))/(np.percentile(loud,94)-np.percentile(loud,23)),0,1)
periodic=np.clip((np.asarray(tonal)-.16)/.52,0,1)
energy=ndimage.gaussian_filter1d((level**.70)*periodic,.65)
active=np.zeros_like(energy)
for _,b,e,_ in words:
    active=np.maximum(active,np.interp(centers,[b-.06,b+.015,e,e+.065],[0.,1.,1.,0.]))
gain={'B':.32,'C':.21,'H':.13,'G':.06,'E':.10,'D':.08}
amount=np.zeros_like(energy)
for r in phones:
    amp=gain.get(r['value'],0)
    if amp:
        left,right=r['start'],r['end']
        amount=np.maximum(amount,amp*np.clip(np.minimum((centers-left)/.024,(right-centers)/.027),0.,1.))
levels=active*energy*amount
data=[[round(t+6.5,5),round(v,5)] for t,v in zip(centers,levels)]
(S/'Chuck_syllable_dynamics.json').write_text(json.dumps(data,separators=(',',':')))
print('VOICED_ENVELOPE',int((levels>.09).sum()),len(levels),np.max(levels))
