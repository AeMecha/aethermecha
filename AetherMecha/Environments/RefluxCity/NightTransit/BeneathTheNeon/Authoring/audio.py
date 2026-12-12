from pathlib import Path
import subprocess,json,sys
import numpy as np
from scipy.io.wavfile import write
from scipy.signal import stft,find_peaks
from scipy.ndimage import gaussian_filter1d
D=Path(__file__).resolve().parents[1]/'Source'
sys.path.insert(0,str(D.parents[1]/'Authoring'))
from train_dialogue import shapes
rate=48000;fps=24;offset=1.5
def decode(p,channels):
 return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(Path.home()/'Downloads'/p),'-ar',str(rate),'-ac',str(channels),'-f','f32le','-']),'<f4').reshape(-1,channels)
def save(n,x):write(D/(n+'.wav'),rate,(np.clip(x,-.999,.999)*32767).astype('int16'))
x=decode('ElevenLabs_2026-12-12T20_03_07__s50_sim75_v4.mp3',1)[:,0]
score=decode('X-999.mp3',2);n=len(score);time=np.arange(n)/rate
save('Conversation',x*.89)
# Derive shot accents from percussion onsets, phrase dynamics from low-frequency power.
mono=score[::4].mean(1);f,t,z=stft(mono,12000,nperseg=1024,noverlap=768)
power=np.abs(z);flux=np.maximum(0,np.diff(np.log1p(160*power),axis=1)).mean(0);peaks=find_peaks(flux,distance=8,prominence=.009)[0]
(D/'score.json').write_text(json.dumps({'beats':t[peaks+1].round(3).tolist(),'time':t[::47].round(3).tolist(),'bass':np.sqrt((power[f<180,:]**2).mean(0))[::47].round(5).tolist()}))
print('score blocks',[(s,round(float(np.sqrt(np.mean(mono[s*12000:(s+5)*12000]**2))),2)) for s in range(0,229,5)])
gain=np.interp(time,[0,.8,1.5,55.7,58.4,63,69,226,230],[.23,.22,.16,.16,.23,.58,.77,.77,.56])
score=score*gain[:,None];save('X999',score)
# Carriage bogies recede under the exterior pull; the lower plant carries a distant mechanical bed.
rng=np.random.default_rng(711);hum=(.010*np.sin(2*np.pi*47*time+.14*np.sin(time*2))+.006*np.sin(2*np.pi*94*time)+.003*np.sin(2*np.pi*171*time))*(.74+.26*np.cos(time*5.9))
env=np.interp(time,[0,.5,55,61,72,139,146,154,165,176,230],[0,1,1,1,.13,.18,.8,.25,.10,.05,0])
air=np.c_[hum*env,np.roll(hum,120)*env];save('TransitAir',air)
mix=score+air;i=round(offset*rate);mix[i:i+len(x)]+=x[:,None]*.89
save('FilmMix',mix)
cmd=['/mnt/MECHA/Applications/Rhubarb-Lip-Sync-1.14.0-Linux/rhubarb','-q','-f','json',str(D/'Conversation.wav')]
cues=json.loads(subprocess.check_output(cmd))['mouthCues']
length=61*24+1
mouth={p:np.zeros((length,5)) for p in ('Jay','Ryder')}
edges=[0,4.85,7.02,9.43,11.5,14.46,18.40,23.72,31,33.26,42.3,44.84,51.83,55.1]
for i in range(length):
 at=i/fps-offset
 if not 0<=at<len(x)/rate:continue
 speaker=('Jay','Ryder')[int(np.searchsorted(edges[1:],at))%2]
 cue=next((c for c in cues if c['start']<=at<c['end']),None)
 if cue:
  sample=x[max(0,round(at*rate)-770):round(at*rate)+770]
  v=min(1,np.sqrt(np.mean(sample**2))*13)
  mouth[speaker][i]=np.array(shapes[cue['value']])*(.42+.58*v)*min(1,v*5)
(D/'mouth.json').write_text(json.dumps({p:gaussian_filter1d(v,.50,axis=0).round(4).tolist() for p,v in mouth.items()}))
