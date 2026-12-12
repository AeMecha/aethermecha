"""Prepare the supplied stereo location recording and place the original line on its own stem."""
from pathlib import Path
import numpy as np
from scipy.io import wavfile
root=Path(__file__).resolve().parents[1];src=root/'Source'
rate=48000;total=494*2000
def put(bus,mono,start,pan,tail=1.0):
    for delay,amp,p in [(0,1.,pan),(.091,.28*tail,-.58*pan),(.183,.18*tail,.36*pan),(.343,.095*tail,-.8*pan),(.506,.047*tail,.7*pan),(.781,.028*tail,-.5*pan)]:
        lo=round((start+delay)*rate);n=min(len(mono),len(bus)-lo)
        if n>0:
            bus[lo:lo+n]+=mono[:n,None]*[np.cos((p+1)*np.pi/4)*amp,np.sin((p+1)*np.pi/4)*amp]
# The supplied stereo field recording is the sole tunnel ambience. Give it
# a little headroom under the line and keep its natural left/right perspective.
import subprocess
recording=src/'Abandoned_tunnel_amb_3.mp3'
raw=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-i',str(recording),'-map','0:a:0','-ar',str(rate),'-ac','2','-f','f32le','-'])
samples=np.frombuffer(raw,dtype='<f4').reshape(-1,2)
start=round(.68*rate);bed=samples[start:start+total].astype(float)*10**(13.5/20)
assert len(bed)==total and np.abs(bed).max()<.6
def write(name,x):
    wavfile.write(src/name,rate,np.int16(np.clip(x,-1,1)*32767))
write('Underworks_Ambience.wav',bed)
sr,voice=wavfile.read(src/'Spyder_Dialogue.wav');assert sr==rate
x=voice.astype(float)/32768.;x*=.70/max(np.max(abs(x)),.0001)
line=np.zeros_like(bed)
put(line,x,36/24+158/24,0,.44)
write('Sump_DialoguePerspective.wav',line)


# A single strike on the cast-iron main. Share the exact contact frame with
# the mercury cache. The pipe's short inharmonic ring dies into the field recording.
f=452;count=round(.94*rate);clock=np.arange(count)/rate
rng=np.random.default_rng(452)
attack=-np.expm1(-clock/.00042)
iron=sum(a*np.exp(-clock/decay)*np.sin(2*np.pi*hz*clock) for hz,a,decay in
         [(781.,.12,.160),(1382.,.42,.205),(2247.,.62,.114),(3418.,.28,.068),(4931.,.15,.033)])
noise=rng.normal(0,1,count)
edge=np.concatenate(([0.],np.diff(noise)))*np.exp(-clock/.0017)*.11
hit=attack*(iron+edge);hit*=.168/np.max(np.abs(hit))
tick=np.zeros((count,2));tick[:,1]=hit*.97
lag=round(.00048*rate);tick[lag:,0]=hit[:-lag]*.255
# Diffuse early reflections stay below the perceived strike.
for dt,gl,gr in [(.031,.072,.047),(.059,.039,.037),(.084,.019,.014)]:
    n=round(dt*rate);tick[n:,:]+=hit[:-n,None]*[gl,gr]
write('Sump_PipeTick.wav',tick)
