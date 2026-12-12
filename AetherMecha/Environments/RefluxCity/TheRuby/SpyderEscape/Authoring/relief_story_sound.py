"""Print the gallery perspectives and conform the approved stems to the picture edit."""
from pathlib import Path
import subprocess, shutil
import numpy as np
from scipy.io.wavfile import read,write
from scipy.signal import butter,sosfilt
from relief_story_edit import EDIT,INTERCUTS,PERFORMANCE
D=Path(__file__).resolve().parents[1]/'Source/Relief';S=D.parent;rate=48000
def sample(path,start,duration):
 raw=subprocess.check_output(['ffmpeg','-v','error','-ss',str(start),'-i',str(path),'-t',str(duration),'-ar','48000','-ac','2','-f','f32le','-'])
 return np.frombuffer(raw,'<f4').reshape(-1,2)
def sound():
 n=INTERCUTS[-1][1]*2000;out=np.zeros((n,2));rng=np.random.default_rng(1254);lib=Path('/home/jasonr/Music/FX/AetherMecha')
 def place(j,f,source,offset,length,level,lo,hi,pan,fade=.17):
  a=sample(source,offset,length);start=(INTERCUTS[j][0]+f)*2000
  a=sosfilt(butter(2,[lo,hi],btype='bandpass',fs=rate,output='sos'),a,axis=0);size=min(len(a),INTERCUTS[j][1]*2000-start);a=a[:size];t=np.arange(size)/rate
  a*=level/max(.015,np.max(abs(a)));a*=(np.minimum(1,t/min(.08,fade))*np.minimum(1,(size/rate-t)/fade))[:,None]*np.sqrt([1-pan,1+pan]);out[start:start+size]+=a
 def fx(pat):return sorted(lib.glob(pat))[0]
 def noise(j,fr,duration,hz,level,pan):
  start=(INTERCUTS[j][0]+fr)*2000;size=min(round(duration*rate),INTERCUTS[j][1]*2000-start);t=np.arange(size)/rate
  y=sosfilt(butter(2,hz,btype='bandpass',fs=rate,output='sos'),rng.normal(size=size));y*=np.minimum(1,t/.04)*np.minimum(1,(size/rate-t)/.25);out[start:start+size]+=level*y[:,None]*np.sqrt([1-pan,1+pan])
 for j,(lo,hi,_) in enumerate(INTERCUTS):
  size=(hi-lo)*2000;t=np.arange(size)/rate;env=np.minimum(1,t/.04)*np.minimum(1,(size/rate-t)/.055)
  hum=np.sin(t*2*np.pi*49+.32*np.sin(t*3.2))*.021+np.sin(t*2*np.pi*99.2)*.008
  out[lo*2000:hi*2000]+=hum[:,None]*env[:,None];noise(j,0,(hi-lo)/24,[81,670],.048,.1)
 for f,amp,pan in [(16,.46,-.43),(38,.47,-.13),(63,.45,.06)]:place(0,f,fx('Weapons/Machine Guns/*compact_sub*'),.09,.23,amp,100,5300,pan,.018)
 place(0,24,fx('Stalker/*monster_slow_exhale*'),.5,1.5,.11,58,1630,.35,.23)
 place(1,14,D/'LIQMvmt-Short,_wet,_slimy_sq-Elevenlabs.mp3',.03,.53,.11,170,1800,.30)
 place(1,36,fx('Stalker/*alien_monster_opens*'),.4,1.65,.19,62,1900,.28,.38)
 place(2,0,D/'Discharge.wav',.83,1.1,.39,62,2250,-.08,.57);place(2,34,S/'Horde_Approach.mp3',4.1,1.61,.23,47,1200,.32,.24)
 noise(3,0,3.58,[240,2700],.069,-.49)
 place(3,17,D/'KeeperRadio.wav',.015,2.18,.10,478,1930,.49,.12)
 place(3,60,fx('Stalker/*Wet_tendril*'),.34,.32,.10,350,3350,.55)
 place(4,2,D/"They're Putting Themselves.mp3",40.43,.89,.25,290,2630,-.10,.05)
 for f,offset,length in [(33,16.31,.20),(43,17.11,.41),(61,16.08,.19)]:place(4,f,D/"They're Putting Themselves.mp3",offset,length,.12,520,2060,.24,.022);noise(4,f,length,[870,3100],.13,.24)
 place(4,12,fx('Stalker/*monster_slow_exhale*'),.36,1.75,.16,70,700,-.31,.24);place(4,52,D/'OverheadDry.wav',.28,1.05,.21,80,1960,.48,.14)
 write(D/'Intercuts.wav',rate,(np.clip(out,-1,1)*32767).round().astype('<i2'))
def conform():
 sr,base=read(D/'PerformanceMix.wav');assert sr==rate and len(base)==PERFORMANCE*2000
 sr,inter=read(D/'Intercuts.wav');pieces=[]
 for i,(name,l,h,p) in enumerate(EDIT):
  a=(base if name=='Performance' else inter)[l*2000:h*2000].astype('float64')
  # Tiny cosine ramps cut the waveform at zero without blunting the report transients.
  ramp=(.5-.5*np.cos(np.linspace(0,np.pi,480)))[:,None]
  if i:a[:480]*=ramp
  if i<len(EDIT)-1:a[-480:]*=ramp[::-1]
  pieces.append(a)
 mix=np.concatenate(pieces).round().astype('<i2');write(D/'Mix.wav',sr,mix)
 sr,first=read(S/'Runner_Mix.wav');write(D/'EscapeAndExchange.wav',sr,np.concatenate([first,mix]))
if __name__=='__main__':
 if not (D/'PerformanceMix.wav').exists():
  sr,a=read(D/'Mix.wav');assert sr==rate and len(a)==PERFORMANCE*2000
  shutil.copyfile(D/'Mix.wav',D/'PerformanceMix.wav')
 sound();conform()
