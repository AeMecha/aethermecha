import bisect, json, subprocess, sys
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.io.wavfile import write
from edit import root, new, start, speaker_starts
sys.path.insert(0,str(root.parent/'Authoring'))
from train_dialogue import shapes
from jay_takes import pickups
src=root/'Source'
rate=48000
def decode(path,ch,seconds):
    data=subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-t',str(seconds),'-ar',str(rate),'-ac',str(ch),'-f','f32le','-'])
    return np.frombuffer(data,'<f4').reshape(-1,ch)
def save(name,x):
    write(src/(name+'.wav'),rate,np.rint(np.clip(x,-.999,.999)*32767).astype('<i2'))
audio_dir=root.parents[3]/'Audio/NightTransit'
voice=decode(audio_dir/'ElevenLabs_2026-12-12T21_42_26__s50_sim75_v4.mp3',1,60)[:,0]
assert 46<len(voice)/rate<46.5
# The picture edit uses the approved facial curves. Rebuild them only when reauthoring picture.
if '--rebuild-original-mouth' in sys.argv:
    save('RecordedExchange',voice)
    cues=json.loads(subprocess.check_output(['/mnt/MECHA/Applications/Rhubarb-Lip-Sync-1.14.0-Linux/rhubarb','-q','-f','json',str(src/'RecordedExchange.wav')]))['mouthCues']
    mouth={n:np.zeros((new[-1]+1,5)) for n in ('Jay','Ryder')}
    for i in range(new[-1]+1):
        t=(i-start)/24
        if not 0<=t<len(voice)/rate: continue
        role=('Jay','Ryder')[(bisect.bisect_right(speaker_starts,t)-1)%2]
        cue=next((q for q in cues if q['start']<=t<q['end']),None)
        if cue:
            a=round(t*rate)
            amp=np.sqrt(np.mean(voice[max(0,a-800):a+801]**2))
            strength=np.clip((amp-.002)*13,0,1)
            mouth[role][i]=np.array(shapes[cue['value']])*(.44+.56*strength)*min(1,strength*5)
    (src/'Visemes.json').write_text(json.dumps({n:gaussian_filter1d(m,.52,axis=0).round(5).tolist() for n,m in mouth.items()},separators=(',',':')))
# Match the integrated level and carriage perspective of the former dialogue stems.
voice_room=.90*np.tanh(voice*1.54/.90)
clock=np.arange(len(voice))/rate
who=np.searchsorted(speaker_starts[1:],clock,side='right')%2
pan=gaussian_filter1d(np.where(who==1,-.083,.083),420)
spoken=voice_room[:,None]*np.sqrt(1+np.c_[-pan,pan])
for channel,delay in [(0,769),(1,1049)]:
    spoken[delay:,channel]+=.038*voice_room[:-delay]
spoken=pickups(spoken,speaker_starts)
save('RecordedExchange',spoken)
for tail in (0,24):
    end=new[-1]+tail
    t=np.arange(end*2000)/rate
    score=decode(audio_dir/'X-999.mp3',2,end/24+.05)[:len(t)]
    # The same entrance, under-dialogue ride, and fade used in the original mix.
    gain=np.interp(t,[0,1.45,2.23,8.6,9.55,(start+len(voice)/2000)/24,end/24],[1,1,.51,.51,.48,.48,.82])
    fade=np.cos(np.clip((t-end/24+1.3)/1.3,0,1)*np.pi/2)**2
    # The score swells beyond the original 30-second edit. Ride that swell
    # to keep the last two lines as intelligible as the opening exchange.
    ride=np.interp(t,[0,20,31,end/24-2.3,end/24-.8,end/24],[1,1,.57,.57,1,1])
    bed=score*(.84*gain*fade*ride)[:,None]
    mix=bed.copy()
    mix[start*2000:start*2000+len(voice)]+=spoken
    assert np.max(np.abs(mix))<1, np.max(np.abs(mix))
    if not tail: save('RecordedBed',bed)
    save(('EpisodeMix' if tail else 'TrainMix'),mix)
print('AUDIO VERIFIED',len(voice)/rate, new[-1],flush=True)
