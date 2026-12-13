"""Continue X-999 on the recording's original sample clock across the exterior cut."""
import subprocess, wave
from pathlib import Path
import numpy as np

root = Path(__file__).resolve().parents[1]
duration = 21
cut = 49
rate = 48000
score = root.parents[3]/'Audio/NightTransit/X-999.mp3'
audio = np.frombuffer(subprocess.check_output(['ffmpeg','-loglevel','error','-i',str(score),
    '-t',str(cut+duration),'-ac','2','-ar',str(rate),'-f','f32le','-']),'<f4').reshape(-1,2)[cut*rate:]
source = root.parent/'RecordedExchange/Source'
def read(path):
    with wave.open(str(path)) as stream:
        return np.frombuffer(stream.readframes(stream.getnframes()),'<i2').reshape(-1,2).astype(float)/32768
def write(path,audio):
    with wave.open(str(path),'wb') as out:
        out.setparams((2,2,rate,0,'NONE','none'))
        out.writeframes(np.rint(np.clip(audio,-.999,.999)*32767).astype('<i2').tobytes())
for name,stem in [('UpperLine','TrainMix'),('EpisodeUpperLine','EpisodeMix')]:
    t=np.arange(len(audio))/rate
    gain=np.interp(t,[0,4.8,12.5,18,21],[.28,.65,.84,.84,.84])
    gain*=np.cos(np.clip((t-19.8)/1.2,0,1)*np.pi/2)**2
    extension=audio*gain[:,None]
    blend=np.clip(t[:rate//2]/.5,0,1)[:,None]
    original=read(source/(stem+'.wav'))[cut*rate:cut*rate+len(blend)]
    extension[:len(blend)]=original*(1-blend)+extension[:len(blend)]*blend
    write(root/'Source'/(name+'.wav'),extension)
