"""Prepare the Sixth Alarm optical insert and the final dream sound cue, on the 24 fps edit."""
from pathlib import Path
import subprocess,tempfile
import numpy as np
from PIL import Image
from scipy.io import wavfile
from scipy import signal
s=Path(__file__).resolve().parents[1]/'Source'
wake=Path('/mnt/MECHA/AetherMecha/Renders/RefluxCity/JaysQuarters/Jay_TheSixthAlarm_CinematicCut.mp4')
rate=48000; length=83*rate
def decoded(path,duration,ss=0):
    raw=subprocess.check_output(['ffmpeg','-v','error','-ss',str(ss),'-i',str(path),'-t',str(duration),'-ar',str(rate),'-ac','2','-f','f32le','-'])
    return np.frombuffer(raw,np.float32).reshape(-1,2)
def write(name,arr):
    pcm=np.rint(np.clip(arr,-.999,.999)*32767).astype(np.int16)
    wavfile.write(s/(name+'.wav'),rate,pcm)
    return pcm
def read(name):
    r,x=wavfile.read(s/(name+'.wav'));assert r==rate
    return x/32767.
with tempfile.TemporaryDirectory() as tmp:
    dest=Path(tmp);subprocess.run(['ffmpeg','-v','error','-i',str(wake),'-vf','crop=1920:804:0:134','-frames:v','48','-start_number','0',str(dest/'%03d.png')],check=True)
    for group in range(6):
        atlas=Image.new('RGB',(3840,3216))
        for j in range(8):
            with Image.open(dest/f'{8*group+j:03}.png') as im:atlas.paste(im,((j%2)*1920,(j//2)*804))
        atlas.save(s/f'T_BG_Alarm_{group}.png',compress_level=2)
music=read('SW_strangeWorld_Opening');city=read('SW_CityBelowStone_Opening')
t=np.arange(7*rate)/rate
# Latch the actual chord underneath the closing title. Continue its strongest
# resolved partials with the stereo balance and relative phases of the record.
n=32768;segment=music[72*rate:72*rate+n]*np.hanning(n)[:,None]
spec=np.fft.rfft(segment,axis=0);strength=np.mean(abs(spec),axis=1)
peaks=signal.find_peaks(strength,distance=4)[0];peaks=peaks[(peaks>36)&(peaks<1500)]
peaks=sorted(peaks,key=lambda k:strength[k],reverse=True)[:18]
t=np.arange(9*rate)/rate;chord=np.zeros((len(t),2))
for k in peaks:
    diff=.5*(strength[k-1]-strength[k+1])/(strength[k-1]-2*strength[k]+strength[k+1])
    hz=(k+np.clip(diff,-.5,.5))*rate/n
    chord+=np.cos(2*np.pi*hz*t[:,None]+np.angle(spec[k]))*np.abs(spec[k])
chord*=.048/np.sqrt(np.mean(chord**2))
score=np.zeros((81*rate,2));score[:len(music)]=music
env=np.interp(t,[0,1.5,3,5.5,7.5,8.95,9],[0,.25,1,.82,.62,.37,0])
score[72*rate:]+=chord*env[:,None]
town=np.zeros((77*rate,2));town[:len(city)]=city
# The last two seconds extend the same supplied ambient bed as its perspective recedes.
extra=decoded('/home/jasonr/Downloads/City_Below_Stone_2026-11-29T212024.mp3',5,85)
env=np.interp(np.arange(len(extra))/rate,[0,.6,2.1,3.2,5],[.34,.34,.22,.08,0])
town[72*rate:]=extra*env[:,None]
inhale=read('SW_JayBreathing')[53*rate:60*rate].copy()*4.0
inhale*=np.interp(np.arange(len(inhale))/rate,[0,.11,6.8,7],[0,1,1,0])[:,None]
alarm=decoded(wake,2,.623);alarm[:96]*=np.linspace(0.,1.,96)[:,None];assert len(alarm)==2*rate
total=np.zeros((length,2),np.int32)
for name,arr,at in [('SW_BG_Score',score,0),('SW_BG_City',town,0),('SW_BG_Breath',inhale,74),('SW_BG_Alarm',alarm,81)]:
    v=write(name,arr);total[at*rate:at*rate+len(v)]+=v.astype(np.int32)
assert np.max(np.abs(total))<32767
wavfile.write(s/'OpeningDream_BlueGate_Mix.wav',rate,total.astype(np.int16))
print('BLUE_GATE_STEMS',abs(total).max())
