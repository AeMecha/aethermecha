"""Cut the sound from the original stereo recordings and independent production effects."""
from pathlib import Path
import numpy as np, subprocess
from scipy.io import wavfile
from scipy import signal,ndimage
src=Path(__file__).resolve().parents[1]/'Source'
sr=48000;spf=sr//24;end=2160;repair_in=763
def read(path):
 b=subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-map','0:a:0','-ar',str(sr),'-ac','2','-f','f32le','-'])
 return np.frombuffer(b,'<f4').reshape(-1,2)
def write(path,b):wavfile.write(path,sr,(np.clip(b,-.999,.999)*32767).round().astype('<i2'))
def normalized(x,gain,target):
 # Maintain the recorded performance's internal dynamics.
 r=np.sqrt(np.mean(x[:len(x)//2400*2400].reshape(-1,2400,2)**2,axis=(1,2)))
 return x*min(target/np.percentile(r,86),gain)
a=read('/home/jasonr/Documents/waking_up_dialog_2.ogg')
r=read('/home/jasonr/Documents/Jay_scene_1.ogg');write(src/'SW_Wake_Recorded.wav',a)
audio=Path('/mnt/MECHA/AetherMecha/Audio')
fx=read(audio/'Jay/SixthAlarm/Wake_MusicAndEffects.wav')
song=read(audio/'TheRuby/SW_TheRuby_1.wav')
m=np.zeros((end*spf,2),np.float32)
t=np.arange(len(m))/sr
def dbcurve(times,db):return 10**(np.interp(t,times,db)/20)
# The effects bed contains clock, room tone, footfalls and club bleed, without any scratch voice.
m[:701*spf]=fx[:701*spf]*.79
m[(701*spf):(763*spf)]=fx[946*spf:1008*spf]*.58
for cut,length in [(701,.05),(763,.32)]:
 k=cut*spf;n=round(length*sr);m[k-n:k]*=np.linspace(1,0,n)[:,None]
 if cut==701:m[k:k+n]*=np.linspace(0,1,n)[:,None]
start=24*sr
music=song[start:start+len(m)]
lp=signal.sosfilt(signal.butter(3,840,fs=sr,output='sos'),music,axis=0)
arrival=np.interp(t,[0,27,32.7,49,51,90],[0,0,.82,.90,1,1])
music=lp*(1-arrival[:,None])+music*arrival[:,None]
music_gain=dbcurve([0,21,24.9,28.8,31.8,33.9,34.2,47.2,48.,50.9,54,89.15,90],[-90,-81,-50,-26,-13,-14,-21,-21,-15,-3.4,-2.8,-2.8,-78])
m+=music*music_gain[:,None]
for off,voice,level in [(96,a,.172),(repair_in+60,r,.183)]:
 b=normalized(voice,3.25,level);k=off*spf;m[k:k+len(b)]+=b
peak=np.max(np.abs(m));m*=min(1,.946/peak)
write(src/'SW_FirstShift_Mix.wav',m)
print('FIRST_SHIFT_MIX',len(m)/sr,peak)
