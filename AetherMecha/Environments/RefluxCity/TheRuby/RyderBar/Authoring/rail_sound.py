"""Print Ryder's bar perspective and the short practical pour at 48 kHz."""
from pathlib import Path
import math
import numpy as np
from scipy import signal
from scipy.io import wavfile
from bar_timing import RYDER, POUR, GLIDE, ICE, action_frame, display_frame

out=Path(__file__).resolve().parents[1]/'Source'
rate,dry=wavfile.read(out/'Ryder_Order.wav');assert rate==48000 and dry.ndim==1
dry=np.pad(dry.astype(float)/32768,(0,round(.30*rate)))
def band(x,hz,kind,order=2):
    return signal.sosfilt(signal.butter(order,hz,fs=rate,btype=kind,output='sos'),x)
def slide(a,b,t):
    f=np.clip((t-a)/(b-a),0,1)
    return f*f*(3-2*f)

direct=band(dry,73,'highpass')
direct-=.21*band(direct,235,'lowpass')+.17*band(direct,5100,'highpass')
direct-=.16*band(direct,[2700,4900],'bandpass')
t=np.arange(len(dry))/rate
close=slide(26/24,42/24,t+RYDER/24)
# Reflection paths from the rail, the opposite wall and ceiling, in metres at 343 m/s.
reflected=band(band(direct,510,'highpass',1),3800,'lowpass')
channels=[]
for idx,paths in enumerate([[(3.4,.094),(8.3,.067),(14.7,.038),(20.1,.025)],
                            [(4.8,.081),(7.1,.073),(12.3,.048),(18.0,.023)]]):
    ir=np.zeros(round(.28*rate))
    for meters,gain in paths:ir[round(meters/343*rate)]+=gain
    # A short, diffuse return behind the early reflections. Independent left/right tails.
    rng=np.random.default_rng(417+idx)
    rt=np.arange(len(ir))/rate
    diffuse=band(rng.normal(0,1,len(ir)),[450,3250],'bandpass')*np.exp(-rt/.061)*slide(.028,.045,rt)
    ir+=.069*diffuse/max(1e-7,np.linalg.norm(diffuse))
    wet=signal.fftconvolve(reflected,ir)[:len(t)]
    pan=(.90+.075*close if idx==0 else 1.-.019*close)
    channels.append(1.30*(pan*(.91+.05*close)*direct+(1.55-.16*close)*wet))
def save(n,samples):
    assert np.max(abs(samples))<.97
    wavfile.write(out/n,rate,np.int16(np.round(samples*32767)))
save('Ryder_AtTheBar.wav',np.stack(channels,axis=1))
# Close pour into ice: a short jet, small bubbles, then two droplets from the spout.
rng=np.random.default_rng(109)
def pour_time(seconds):
    return (display_frame(136+24*seconds)-POUR)/24
t=np.arange(round((pour_time(1.34)+.18)*rate))/rate
body=band(rng.normal(size=len(t)),[690,5700],'bandpass')
jet=slide(0,pour_time(.19),t)*(1-slide(pour_time(.97),pour_time(1.21),t))
snd=.021*body*jet*(.81+.19*np.sin(2*np.pi*(6.1*t+.55*t*t)))
for source in [.09,*np.arange(.17,1.15,.051),1.22,1.34]:
    when=pour_time(source+rng.uniform(-.012,.012));u=np.maximum(t-when,0)
    resonance=rng.uniform(780,1760)
    snd+=.015*np.sin(2*np.pi*(resonance*u+1500*u*u))*np.exp(-u*78)*slide(0,.0018,u)
for source,f,g in [(.048,2220,.036),(.185,2810,.023),(.93,2030,.020)]:
    u=np.maximum(t-pour_time(source),0)
    snd+=g*sum(a*np.sin(2*np.pi*f*r*u)*np.exp(-u*d) for a,r,d in [(1,1,22),(.42,1.81,35)])*slide(0,.0012,u)
save('Cordial_over_ice.wav',snd)
# The wet brass gives a short sliding sound. Let the catch's crystal transient punctuate it.
t=np.arange(round((ICE-GLIDE+4)/24*rate))/rate
sample_frames=np.arange(GLIDE,ICE+6)
src=np.interp(t*24+GLIDE,sample_frames,[action_frame(f) for f in sample_frames])
travel=np.clip((src-208)/27.,0.,1.)
distance=(1-(1-travel)**2)*slide(0,.19,travel)
speed=np.maximum(0,np.gradient(distance)*rate)
rubbing=band(rng.normal(size=len(t)),[185,1850],'bandpass')+.28*band(rng.normal(size=len(t)),[2400,4400],'bandpass')
sound=.030*rubbing*np.sqrt(speed/max(speed))*(.82+.18*np.sin(distance*137))
for distance_mark,level,pitch in [(.14,.011,2180),(.63,.008,2760)]:
    when=t[np.argmin(abs(distance-distance_mark))]
    u=np.maximum(t-when,0)
    sound+=level*np.sin(2*np.pi*pitch*u)*np.exp(-u*32)*slide(0,.0018,u)
save('Glass_on_rail.wav',sound)
