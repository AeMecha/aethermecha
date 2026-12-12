from pathlib import Path
import numpy as np,json,subprocess
from scipy.io import wavfile
from scipy import signal,ndimage
src=Path(__file__).resolve().parents[1]/'Source'
r,dr=wavfile.read('/tmp/rubyprime/drums.wav'); dr=dr/32768.
def band(a,lo,hi):return signal.sosfilt(signal.butter(3,[lo,hi],fs=r,btype='bandpass',output='sos'),a)
def env(a):return np.sqrt(np.mean(a[:len(a)//160*160].reshape(-1,160)**2,axis=1))
x=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i','/home/jasonr/Music/AetherMecha/SensualPrime.mp3','-ac','1','-ar',str(r),'-f','f32le','-']),'<f4')
low=env(band(dr,38,129));hi=env(band(dr,1250,6400));mid=env(band(x,200,2200));total=env(x);flux=np.maximum(0,low-ndimage.shift(low,3,mode='nearest',order=0));peaks=signal.find_peaks(flux,distance=17,prominence=.014)[0]
strong=peaks[(low[peaks]>.085)&(flux[peaks]>.035)]
np.savez('/tmp/rubyprime/energy.npz',low=low,hi=hi,mid=mid,total=total,flux=flux)
def tempo():
 t=np.arange(len(low))/100;sc=[]
 for bpm in np.arange(76,165,.025):
  z=(np.exp(2j*np.pi*strong/100*bpm/60)*np.minimum(flux[strong],.35)).sum()
  sc.append((abs(z),bpm,np.angle(z)%(2*np.pi)))
 a,b,phi=max(sc);return float(b),float(phi/(2*np.pi)*60/b)
bpm,off=tempo()
out={'bpm':bpm,'offset':off,'beats':np.round(np.arange(off,len(x)/r,60/bpm),4).tolist(),'kicks':[[round(i/100,3),round(float(min(1.,flux[i]/np.percentile(flux[strong],90))),3)] for i in strong]}
(src/'rhythm.json').write_text(json.dumps(out))
print('Tempo',bpm,off,'kicks',len(strong))
for t in range(0,int(len(x)/r),4):
 s=slice(t*100,(t+4)*100);print(t,*[round(float(v[s].mean()),3) for v in (total,mid,low,hi)],len(strong[(strong>=t*100)&(strong<(t+4)*100)]))
