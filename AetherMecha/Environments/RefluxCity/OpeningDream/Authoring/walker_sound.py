"""Conform the supplied stereo mechanical recordings beneath strangeWorld; retain the existing mix elsewhere."""
from pathlib import Path
import json,subprocess
import numpy as np
from scipy import signal
from scipy.io import wavfile
from walker_cues import CUES
s=Path(__file__).resolve().parents[1]/'Source';effects=s/'Walker';rate=48000;per=2000
r,base=wavfile.read(s/'OpeningDream_ReturningGaze_Mix.wav');assert r==rate
r,score=wavfile.read(s/'SW_ReturningGaze_Score.wav');assert r==rate
total=base.astype(np.int32);records={}
def energy(x,seconds):
 samples=np.mean(x*x,axis=1);n=round(seconds*rate);cs=np.r_[0.,np.cumsum(samples)]
 return np.sqrt(np.maximum((cs[n:]-cs[:-n])/n,1e-14))[::240]
def measured(x):
 # Mid-band-weighted RMS lets the clunk read without taking over the score's low end.
 sos=signal.butter(2,96.,'highpass',fs=rate,output='sos')
 return signal.sosfilt(sos,x,axis=0)
for name,filename,first,last,start in CUES:
 treads=name=='SW_LoaderTreads'
 path=Path('/home/jasonr/Downloads')/filename
 raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-ar',str(rate),'-ac','2','-f','f32le','-'])
 decoded=np.frombuffer(raw,np.float32).reshape(-1,2);length=(last-first)*per
 x=decoded[round(start*rate):round(start*rate)+length].astype(float);assert len(x)==length
 t=np.arange(length)/rate
 x=signal.sosfilt(signal.butter(2,(56. if treads else 72.),'highpass',fs=rate,output='sos'),x,axis=0)
 x=signal.sosfilt(signal.butter(2,(4700. if treads else 5900.),'lowpass',fs=rate,output='sos'),x,axis=0)
 env=np.interp(t,[0,.028,t[-1]-(.55 if treads else .45),t[-1]],[0,1,1,0])
 if treads:env*=np.interp(t,[0,1.45,2.15,3.15,4.0],[.8,1,.91,.84,.69])
 x*=env[:,None]
 scorepart=score[first*per:last*per].astype(float)/32768.
 sw=measured(scorepart);fx=measured(x)
 ratios={n:np.max(energy(fx,n)/energy(sw,n)) for n in (.10,.40)}
 # Respect both the short impact and its rolling energy. Keep the music at its approved level.
 gain=min(10**(-12./20)/ratios[.10],10**(-16./20)/ratios[.40])
 pcm=np.rint(np.clip(x*gain,-.999,.999)*32767.).astype(np.int16)
 total[first*per:last*per]+=pcm.astype(np.int32);wavfile.write(effects/(name+'.wav'),rate,pcm)
 records[name]={'source':filename,'start_frame':first,'end_frame':last,'source_in_seconds':start,'gain_db':round(20*np.log10(gain),2),'loudest_100ms_vs_music_db':round(20*np.log10(ratios[.10]*gain),2),'loudest_400ms_vs_music_db':round(20*np.log10(ratios[.40]*gain),2)}
assert abs(total).max()<32767
wavfile.write(s/'OpeningDream_CanopySeal_Mix.wav',rate,total.astype(np.int16))
(effects/'Loader_cue_sheet.json').write_text(json.dumps(records,indent=2))
print(json.dumps(records), 'peak dBFS',20*np.log10(abs(total).max()/32768.))

