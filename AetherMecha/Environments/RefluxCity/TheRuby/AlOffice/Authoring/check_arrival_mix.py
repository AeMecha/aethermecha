"""Measure what came out of the PIE audio mixer, including both sides of the dialogue."""
from pathlib import Path
import numpy as np,json
from scipy.io import wavfile
from scipy.signal import correlate
S=Path(__file__).resolve().parents[1]/'Source';r,cap=wavfile.read('/tmp/aloffice/ServiceCallPIE.wav')
cap=cap.astype(float)/32768;found={}
starts={name:start/48000 for name,start,stop,gain in json.loads((S/'Arrival/cues.json').read_text())['tracks']}
for n,at in [('CheckIn',2.27),('Al',2.51),('Yeah',.51),('Check',2.24)]:
    start=starts[n]
    _,x=wavfile.read(S/(n+'.wav'));sn=x[round(at*r):round((at+.32)*r)].astype(float)/32768.
    j=int((start+at-1)*r);buf=cap[j:j+3*r]
    best=(-1,0,0)
    for ch in range(buf.shape[1]):
        score=correlate(buf[:,ch],sn,'valid',method='fft');k=int(score.argmax())
        v=buf[k:k+len(sn),ch]
        if np.std(v)>1e-8:
            coef=np.corrcoef(v,sn)[0,1]
            if coef>best[0]:best=coef,(j+k)/r-at,ch
    found[n]=[round(float(best[0]),4),round(best[1],4),best[2]]
    assert best[0]>.83,(n,best)
for n in ('CheckIn','Yeah','Check'):
    assert abs(found[n][1]-found['Al'][1]-(starts[n]-starts['Al']))<.065,found
print(found)
(S/'Arrival/pie_mix.json').write_text(json.dumps(found,indent=2))
