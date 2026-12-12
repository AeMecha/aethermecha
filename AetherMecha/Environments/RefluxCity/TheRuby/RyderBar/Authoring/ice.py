from pathlib import Path
import numpy as np
from scipy.io.wavfile import write
s=48000;t=np.arange(int(.72*s))/s;wave=np.zeros_like(t)
for delay,loud,pitch in [(0,.7,1),(.066,.37,1.19),(.19,.12,.88)]:
    x=np.maximum(t-delay,0)
    for f,amp,decay in [(1220,.37,13),(2540,.58,18),(3917,.31,27),(5610,.16,40)]:
        wave+=loud*amp*np.sin(2*np.pi*f*pitch*x)*np.exp(-decay*x)*np.minimum(x/.0025,1)
write(Path(__file__).resolve().parents[1]/'Source/Ice_on_brass.wav',s,np.int16(wave/max(abs(wave))*.13*32767))
