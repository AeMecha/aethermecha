"""Fit the supplied two-person performance to the existing Night Transit picture clock."""
import bisect
import json
from pathlib import Path
import subprocess
import sys
import tempfile

import numpy as np
from scipy.io.wavfile import write
from scipy.ndimage import gaussian_filter1d

from edit import root, new, start, speaker_starts
sys.path.insert(0, str(root.parent/'Authoring'))
from train_dialogue import shapes

src = root/'Source'
audio_dir = root.parents[3]/'Audio/NightTransit'
recording = audio_dir/'ElevenLabs_2026-12-13T02_16_12__s50_sim75_v4.mp3'
rate = 48000
duration = 46.4
# Inter-speaker boundaries fall in the recorded room tone. Source and picture both open on Jay.
source_starts = (0,5.28,7.24,9.95,12.18,15.39,20.97,27.08,30.80,36.36,47.96,50.96)
# Interior pauses only. Trim inside quiet intervals so consonants, breaths and word tails survive.
pauses = (
    ((1.70,2.18),(3.37,3.85)), (), ((7.62,8.08),(8.67,9.08)), (),
    ((12.79,13.17),), ((16.76,16.98),), ((22.14,22.36),(24.80,25.06),(25.48,25.70)),
    ((27.81,27.91),(29.42,29.56)), ((32.06,32.20),(33.43,33.78)),
    ((38.08,38.27),(39.04,39.19),(40.85,41.22),(45.17,45.45)), ((48.71,49.16),)
)

def decode(path, channels):
    data = subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-ar',str(rate),
                                    '-ac',str(channels),'-f','f32le','-'])
    return np.frombuffer(data,'<f4').reshape(-1,channels)

def save(path, sound):
    assert np.max(np.abs(sound)) < 1, (path, np.max(np.abs(sound)))
    write(path, rate, np.rint(sound*32767).astype('<i2'))

def fit_turn(raw, begin, end, target_samples, quiet):
    parts = []
    cursor = round(begin*rate)
    surplus = max(0, round((end-begin)*rate)-target_samples)
    for a,b in quiet:
        # Keep at least 0.18 s of this pause, plus the untreated breath margins.
        trim = min(surplus, max(0, round((b-a-.18)*rate)))
        if trim:
            middle = round((a+b)*.5*rate)
            lo = middle-trim//2
            hi = lo+trim
            ramp = np.linspace(0,1,144)
            block = raw[cursor:lo].copy()
            block[-len(ramp):] = block[-len(ramp):]*(1-ramp) + raw[hi-len(ramp):hi]*ramp
            parts.append(block)
            cursor = hi
            surplus -= trim
    parts.append(raw[cursor:round(end*rate)])
    line = np.concatenate(parts)
    tempo = len(line)/target_samples
    # Time-stretch only when the picture slot requires it. Pad the ends for the analysis window.
    if abs(tempo-1) > .001:
        pad = 4800
        padded = np.pad(line,pad)
        data = subprocess.check_output(['ffmpeg','-v','error','-f','f32le','-ar',str(rate),
            '-ac','1','-i','pipe:0','-af',f'rubberband=tempo={tempo:.10f}:pitchq=quality',
            '-f','f32le','pipe:1'],input=padded.astype('<f4').tobytes())
        lead = round(pad/tempo)
        line = np.frombuffer(data,'<f4')[lead:lead+target_samples].copy()
    line = np.pad(line[:target_samples],(0,max(0,target_samples-len(line))))
    ramp = np.linspace(0,1,240)
    line[:len(ramp)] *= ramp
    line[-len(ramp):] *= ramp[::-1]
    return line

def mouth_curves(voice):
    with tempfile.TemporaryDirectory() as tmp:
        guide = Path(tmp)/'dialogue.wav'
        save(guide,voice)
        cues = json.loads(subprocess.check_output([
            '/mnt/MECHA/Applications/Rhubarb-Lip-Sync-1.14.0-Linux/rhubarb','-q','-f','json',
            str(guide)]))['mouthCues']
    mouth = {role:np.zeros((new[-1]+1,5)) for role in ('Jay','Ryder')}
    for cue in cues:
        for frame in range(start+int(np.ceil(cue['start']*24)),start+int(np.ceil(cue['end']*24))):
            t=(frame-start)/24
            if t>=duration: continue
            role=('Jay','Ryder')[(bisect.bisect_right(speaker_starts,t)-1)%2]
            pos=round(t*rate)
            level=np.sqrt(np.mean(voice[max(0,pos-800):pos+801]**2))
            strength=np.clip((level-.002)*13,0,1)
            mouth[role][frame]=np.asarray(shapes[cue['value']])*(.44+.56*strength)*min(1,strength*5)
    curves={role:gaussian_filter1d(values,.52,axis=0).round(5).tolist() for role,values in mouth.items()}
    (src/'Visemes.json').write_text(json.dumps(curves,separators=(',',':')))

def main():
    raw = decode(recording,1)[:,0]
    targets = (*speaker_starts,duration)
    assert abs(len(raw)/rate-source_starts[-1])<.02
    voice = np.concatenate([fit_turn(raw,source_starts[i],source_starts[i+1],
                            round(targets[i+1]*rate)-round(targets[i]*rate),intervals)
                            for i,intervals in enumerate(pauses)])
    voice_room = .90*np.tanh(voice*1.54/.90)
    time=np.arange(len(voice))/rate
    who=np.searchsorted(speaker_starts[1:],time,side='right')%2
    pan=gaussian_filter1d(np.where(who==1,-.083,.083),420)
    spoken=voice_room[:,None]*np.sqrt(1+np.c_[-pan,pan])
    for channel,delay in ((0,769),(1,1049)):
        spoken[delay:,channel]+=.038*voice_room[:-delay]
    save(src/'RecordedExchange.wav',spoken)
    mouth_curves(voice)
    score=decode(audio_dir/'X-999.mp3',2)
    for tail,name in ((0,'TrainMix'),(24,'EpisodeMix')):
        end=new[-1]+tail
        t=np.arange(end*2000)/rate
        gain=np.interp(t,[0,1.45,2.23,8.6,9.55,start/24+duration,end/24],[1,1,.51,.51,.48,.48,.82])
        fade=np.cos(np.clip((t-end/24+1.3)/1.3,0,1)*np.pi/2)**2
        ride=np.interp(t,[0,20,31,end/24-2.3,end/24-.8,end/24],[1,1,.57,.57,1,1])
        bed=score[:len(t)]*(.84*gain*fade*ride)[:,None]
        mix=bed.copy()
        mix[start*2000:start*2000+len(spoken)]+=spoken
        save(src/(name+'.wav'),mix)
        if not tail: save(src/'RecordedBed.wav',bed)
if __name__=='__main__':
    main()
