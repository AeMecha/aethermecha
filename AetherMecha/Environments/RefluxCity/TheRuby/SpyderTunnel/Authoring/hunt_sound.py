"""Lay out the three supplied performances on the 24 fps hunt timeline."""
from pathlib import Path
import subprocess,json
import numpy as np
from scipy.io import wavfile
src=Path(__file__).resolve().parents[1]/'Source';rate=48000;frame=2000;duration=900*frame
def read(file):
    raw=subprocess.check_output(['ffmpeg','-v','error','-nostdin','-i',str(src/file),'-ar',str(rate),'-ac','2','-f','f32le','-'])
    return np.frombuffer(raw,'<f4').reshape(-1,2).copy()
def ease(v):v=np.clip(v,0,1);return v*v*(3-2*v)
def envelope(t,keys):
    env=np.full(t.shape,keys[-1][1],dtype=float)
    for (lo,a),(hi,b) in zip(keys,keys[1:]):
        mask=(t>=lo)&(t<hi);env[mask]=a+(b-a)*ease((t[mask]-lo)/(hi-lo))
    return env[:,None]
def write(name,pcm):
    assert np.max(abs(pcm))<.988,(name,np.max(abs(pcm)))
    wavfile.write(src/('Hunt_'+name+'.wav'),rate,(pcm*32767).astype('<i2'))
# The bed begins over Spyder's reaction to the tap. Keep the old location recording continuous.
pre=(494-463)*frame
base=read('MUSCLoop-Dark_suspenseful_hor-Elevenlabs.mp3')
length=duration+pre
dread=np.resize(base,(length,2))
xf=rate*2;seam=len(base)-xf
if seam<length:
    tail=base[3*rate:3*rate+length-seam].copy()
    assert len(tail)==length-seam
    tail[:xf]=base[seam:]*(1-ease(np.arange(xf)/xf)[:,None])+tail[:xf]*ease(np.arange(xf)/xf)[:,None]
    dread[seam:]=tail
td=np.arange(len(dread))/rate-pre/rate
dread*=envelope(td,[(-pre/rate,0),(-.74,0),(.65,1.3),(7,1.77),(13.6,2.20),(15.8,1.42),(18.7,.53),(21,.31),(24.5,.41),(25,.32),(33.8,.39),(35.0,.65),(36.5,.32),(37.5,0)])
# The score and room have their own approved gain automation, including
# the section of room tone used under the close shot of the falling drop.
speech=np.load(src/'HuntMixDucking10ms.npy')
duck=1-.59*np.interp(td-25,np.arange(len(speech))*.01,speech,left=0,right=0)
dread*=duck[:,None]
write('Dread',dread)
cue=read('GOREMisc-horror_movie_suspens-Elevenlabs.mp3');tc=np.arange(len(cue))/rate
cue*=.39*envelope(tc,[(0,0),(.14,1),(4.4,1),(6.15,.78),(6.88,0)])
write('Outline',cue)
growl=read('GOREMisc-Sound_of_a_monster_g-Elevenlabs.mp3');tg=np.arange(len(growl))/rate
growl*=.60*envelope(tg,[(0,0),(.065,.91),(.51,1),(4.98,1),(5.56,0)])
# Two diffuse reflections stay beneath the original near-field growl.
dry=growl.copy()
for delay,amp in [(.057,.095),(.113,.045)]:
    i=round(delay*rate);growl[i:]+=dry[:-i,::-1]*amp
write('Growl',growl)
amb=read('Abandoned_tunnel_amb_3.mp3');idx0=round(.68*rate)+494*frame
idx=np.arange(duration);a=amb[(idx0+idx)%len(amb)];b=amb[(idx+round(.8*rate))%len(amb)];cross=ease((idx/rate-1.24)/1.60)[:,None]
# Cross to another stretch of the original field recording before the file wraps.
late=amb[(idx-24*rate+round(4.3*rate))%len(amb)]
xf=ease((idx/rate-24.3)/1.8)[:,None];b=b*(1-xf)+late*xf
air=(a*(1-cross)+b*cross)*10**(13.5/20)
air*=envelope(idx/rate,[(0,1),(12,.88),(18,.66),(23,.79),(25,.58),(33.9,.58),(35.5,.97),(37.5,.86)])
air*=duck[pre:,None]
write('Air',air)
from recognition_dialogue import recognition_mix
dialog=recognition_mix(src,rate)
write('Recognition',dialog)
full=air.copy();full[:len(dread)-pre]+=dread[pre:]
# A small, wet release from the far side of the tunnel, between recorded phrases.
ct=np.arange(round(.36*rate))/rate
rng=np.random.default_rng(47)
pulse=np.zeros(len(ct))
for delay,amp in [(0,.091),(.014,.041),(.071,.015)]:
    tt=np.maximum(0,ct-delay)
    pulse+=amp*(ct>=delay)*(1-np.exp(-tt*2100))*np.exp(-tt*92)*(np.sin(2*np.pi*(1430*tt+930*tt*np.exp(-tt*85)))+.35*np.sin(2*np.pi*2970*tt)+.19*rng.normal(size=len(ct)))
click=np.column_stack([.48*pulse,.87*pulse]);write('Click',click)
for start,data in [(348,cue),(452,growl),(600,dialog),(709,click)]:full[start*frame:start*frame+len(data)]+=data
assert np.max(abs(full))<.96,np.max(abs(full))
env=np.sqrt(np.mean(growl[:len(growl)//frame*frame].reshape(-1,frame,2)**2,axis=(1,2)))
env=np.convolve(np.pad(env,(3,3),mode='edge'),[.065,.12,.18,.27,.18,.12,.065],mode='valid')
(src/'HuntGrowlEnvelope.json').write_text(json.dumps(np.round(env/max(env),5).tolist()))
print('HUNT AUDIO',len(full)/rate,'seconds; peak',20*np.log10(np.abs(full).max()),'dBFS')


# For the native on-set subsection, apply the same nine-frame prelap as the feature conform.
_,house=wavfile.read(src.parents[1]/'SensualPrime/Source/HouseMotion/HouseMix.wav')
assert _==rate
cut=4614*frame;tail=house[cut-9*frame:cut].astype('f8')/32767
weight=ease(np.linspace(0,1,len(tail)))[:,None]
write('ReturnBleed',(tail-full[-len(tail):])*weight)

from saliva_audio import build as extend_for_saliva
extend_for_saliva(src)
