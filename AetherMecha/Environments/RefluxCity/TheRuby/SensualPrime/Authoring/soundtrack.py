"""Conform the two original stereo performances, keep an independently editable crowd bed."""
from pathlib import Path
import numpy as np,subprocess,json
from scipy.io import wavfile
from scipy import signal,ndimage
src=Path(__file__).resolve().parents[1]/'Source';r=48000;fps=24
def read(path):
 return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-ar','48000','-ac','2','-f','f32le','-']),'<f4').reshape(-1,2)
def save(n,a):wavfile.write(src/(n+'.wav'),r,(np.clip(a,-1,1)*32767).round().astype('int16'))
speech_in=156;song_in=1542
rh=json.loads((src/'rhythm.json').read_text());st=song_in/24
climax=min(rh['kicks'],key=lambda p:abs(p[0]-224.02))[0];outage=song_in+round(232.26*24);end=outage+36
vox=read('/home/jasonr/Music/AetherMecha/SensualPrime_DJ.mp3');song=read('/home/jasonr/Music/AetherMecha/SensualPrime.mp3')
# Local tempo drifts across sections. Anchor beats on the separated kick and interpolate only between attacks.
k=np.array([v[0] for v in rh['kicks']]);beats=list(rh['beats']);i0=np.searchsorted(k,72.8);i1=np.searchsorted(k,232.27)
close=k[i0:i1];steps=np.diff(close);period=.54
anch=[float(close[0])]
for tm in close[1:]:
 d=tm-anch[-1];n=round(d/period)
 if n<1:continue
 if n<15 and abs(d/n-period)<.071:
  period=.88*period+.12*d/n;anch.extend(np.linspace(anch[-1],tm,n+1)[1:].tolist())
 elif d>1.6:
  anch.extend(np.linspace(anch[-1],tm,max(2,n+1))[1:].tolist())
beats=[v for v in beats if v<anch[0]-.24]+anch
timeline={'speech':speech_in,'song':song_in,'climax':song_in+round(climax*24),'outage':outage,'end':end,'beats':[round(st*24+b*24) for b in beats if st+b<outage/24],'kicks':[[song_in+round(t*24),v] for t,v in rh['kicks'] if song_in+t*24<outage],'reactions':[]}
words=json.loads((src/'word_times.json').read_text())
for i,tag,powr in [(27,'Finest filth',.48),(54,'The vanished civilization',.28),(67,'Damn good time',.66),(83,'Sensual Prime',.50),(101,'No liability',.72),(109,'Wake the dead',1.)]:
 timeline['reactions'].append([speech_in+round((words[i][2]+.12)*24),tag,powr])
(src/'timeline.json').write_text(json.dumps(timeline,indent=1))
room=np.zeros((song_in*2000,2),'f');rng=np.random.default_rng(7824)
house=read('/home/jasonr/Music/AetherMecha/TheRuby_1.mp3')[24*r:31*r]
t=np.arange(len(house))/r
room[:len(house)]+=house*(.65*np.interp(t,[0,3.9,6.21,7],[1,1,0,0]))[:,None]
def spatial(add,start,pan):
 a=max(0,round(start*r));n=min(len(add),len(room)-a)
 if n>0:room[a:a+n]+=add[:n,None]*np.sqrt([1-pan,pan])
room+=signal.sosfilt(signal.butter(2,[170,1100],fs=r,btype='bandpass',output='sos'),rng.normal(0,.010,room.shape),axis=0)
for f,tag,amp in timeline['reactions']:
 for j in range(round(7+25*amp)):
  s=f/24+rng.uniform(.015,.75);pan=rng.uniform(.05,.95)
  for rep in range(rng.integers(2,5)):
   tt=np.arange(round(r*.12))/r
   clap=signal.sosfilt(signal.butter(2,[800,4000],fs=r,btype='bandpass',output='sos'),rng.normal(0,1,len(tt)))*np.exp(-tt*65)
   spatial(clap*.031*amp,s+rep*rng.uniform(.18,.32),pan)
 for j in range(3 if amp>.6 else 1):
  length=rng.uniform(.36,.78);tt=np.arange(round(r*length))/r;env=np.sin(np.pi*tt/length)**1.4
  hz=rng.uniform(1050,1600)+210*np.sin(np.pi*tt/length)+18*np.sin(tt*30)
  spatial(np.sin(2*np.pi*np.cumsum(hz)/r)*env*.015*amp,f/24+.18+j*.20,rng.uniform(.1,.9))
 for j in range(round(5*amp)):
  dur=rng.uniform(.35,.78);tt=np.arange(int(r*dur))/r;f0=rng.uniform(155,255)*(1+.21*np.sin(tt/dur*np.pi));ph=2*np.pi*np.cumsum(f0)/r
  y=sum(np.sin(h*ph)*(np.exp(-((h*f0-690)/240)**2)+.45*np.exp(-((h*f0-1080)/330)**2))/h for h in range(1,14))
  spatial(y*np.sin(np.pi*tt/dur)**2*.039*amp,f/24+rng.uniform(.11,.5),rng.uniform(.1,.9))
gain=.87
room*=gain;vox=vox*.91*gain
music=song[:(outage-song_in)*2000].copy()*.86*gain;music[-120:]*=np.linspace(1,0,120)[:,None]
save('Ruby_Room',room);save('Chuck_PA',vox);save('Sensual_Prime',music)
master=np.zeros((end*2000,2),'f');master[:len(room)]=room;master[speech_in*2000:speech_in*2000+len(vox)]+=vox;master[song_in*2000:outage*2000]=music
# A fast fuse rupture on the first black frame, then transformer wind-down and two short wall returns.
tt=np.arange(r)/r
noise=np.random.default_rng(173).normal(size=r)
arc=signal.sosfilt(signal.butter(3,[680,9200],fs=r,btype='bandpass',output='sos'),noise)
def slap(tau,decay):
 t=np.maximum(tt-tau,0)
 return (tt>=tau)*(1.-np.exp(-t/.00027))*np.exp(-t/decay)
crack=np.tanh(2.25*arc)*(.79*slap(0,.036)+.47*slap(.0057,.014)+.23*slap(.041,.020))
pressure=np.sin(2*np.pi*(54*tt+1.51*(1-np.exp(-tt/.021))))*.65*slap(0,.067)
phase=2*np.pi*(37*tt+430*.132*(1-np.exp(-tt/.132)))
inverter=(np.sin(phase)+.23*np.sin(2*phase)+.09*np.sin(5*phase))*.23*slap(.002,.163)
dry=crack+pressure+inverter
power=np.stack([dry+.20*np.r_[np.zeros(1140),dry[:-1140]],.97*dry+.22*np.r_[np.zeros(1840),dry[:-1840]]],axis=1)
power*=np.clip((.96-tt)/.13,0,1)[:,None]
power*=.93/np.max(np.abs(power))
save('Power_Down',power)
master[outage*2000:outage*2000+r]=np.rint(power*32767)/32767
assert abs(master).max()<1
save('Review_Mix',master)
print('MASTER',end/24,climax,outage/24,np.max(np.abs(master)))
