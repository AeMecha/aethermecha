"""Carry the source stereo performance through the vision and release into the alarm."""
from pathlib import Path
import subprocess
import numpy as np
from scipy.io import wavfile
s=Path(__file__).resolve().parents[1]/'Source'
rate,old=wavfile.read(s/'SW_BG_Score.wav');assert rate==48000
original=Path('/home/jasonr/Music/AetherMecha/strangeWorld.mp3')
raw=subprocess.check_output(['ffmpeg','-loglevel','error','-i',str(original),'-t','77','-ar',str(rate),'-ac','2','-f','f32le','-'])
record=np.frombuffer(raw,np.float32).reshape(-1,2)
start=72*rate;tail=record[(72-4)*rate:]
# Match the approved track level immediately before the former chord enters.
anchor=record[(71-4)*rate:(72-4)*rate].astype(float)
gain=np.sum(anchor*old[71*rate:start])/np.sum(anchor*anchor)
t=np.arange(len(tail))/rate+72
def ramp(t,a,b):
    x=np.clip((t-a)/(b-a),0,1)
    return x*x*(3-2*x)
# The band recedes at the glimpse, with the last quarter second left to Jay's breath.
fade=(1-ramp(t,73.8,80.72))**1.45;join=ramp(t,72,72.42)
score=old.copy();score[start:]=np.rint((1-join[:,None])*old[start:]+(join*fade)[:,None]*gain*tail).astype(np.int16)
wavfile.write(s/'SW_ReturningGaze_Score.wav',rate,score)
_,previous=wavfile.read(s/'OpeningDream_BlueGate_Mix.wav');mix=previous.astype(np.int32);mix[:len(score)]+=score.astype(np.int32)-old
assert abs(mix).max()<32767 and np.array_equal(mix[:start],previous[:start]) and np.array_equal(mix[len(score):],previous[len(score):])
wavfile.write(s/'OpeningDream_ReturningGaze_Mix.wav',rate,mix.astype(np.int16))
print('RETURNING_SCORE_READY',gain,abs(mix).max())

