"""The two supplied performances share a 24 fps edit with the native sequence."""
from pathlib import Path
import json, subprocess
import numpy as np
from scipy.io.wavfile import read, write
from scipy.signal import butter, sosfilt
from scipy.ndimage import gaussian_filter1d

source = Path(__file__).resolve().parents[1] / 'Source'
rate = 48000
start = {'Jay_Recollection': 49, 'LowerLine_Exchange': 234}
# Changes of speaker fall in the recorded pauses; no dialogue has been retimed.
turns = [(0,1.96,'Ryder'),(1.96,10.12,'Jay'),(10.12,16.54,'Ryder'),(16.54,19.68,'Jay')]
shapes = {'X':(0,0,0,0,0),'A':(0,0,0,0,0),'B':(.13,.49,0,.14,0),'C':(.40,.10,0,.53,0),
          'D':(.82,0,0,.08,.03),'E':(.12,0,.10,0,.78),'F':(.06,0,.72,0,.12),'G':(.10,.31,0,.17,0),'H':(.20,.29,0,.19,0)}

def wav(name,x):
    write(source/(name+'.wav'),rate,np.rint(np.clip(x,-.995,.995)*32767).astype('<i2'))

def generate():
    n=rate*30
    speech=np.zeros((n,2))
    mouth={who:np.zeros((721,5)) for who in ('Jay','Ryder')}
    for name,frame in start.items():
        x=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(source/(name+'.mp3')),'-ac','1','-ar',str(rate),'-f','f32le','-']),'<f4')
        x=sosfilt(butter(2,72,fs=rate,btype='highpass',output='sos'),x)
        x*=1.43 if name=='Jay_Recollection' else 1.31
        x=.86*np.tanh(x/.86)
        tl=np.arange(len(x))/rate
        pan=np.zeros(len(x))
        roles=turns if name=='LowerLine_Exchange' else [(0,len(x)/rate,'Jay')]
        for lo,hi,role in roles:
            sel=(tl>=lo)&(tl<hi)
            pan[sel]=(-.095 if role=='Ryder' else .095) if name=='LowerLine_Exchange' else 0.
        stereo=x[:,None]*np.sqrt(1+np.c_[-pan,pan])
        if name=='LowerLine_Exchange':
            for channel,delay in ((0,769),(1,1049)):
                stereo[delay:,channel]+=.047*x[:-delay]
        wav(name,stereo)
        speech[frame*2000:frame*2000+len(x)]+=stereo
        # Analyze the unpanned speech for phonemes, and gate by size of the spoken vowel.
        mono=source/(name+'_guide.wav');write(mono,rate,np.rint(x*32767).astype('<i2'))
        proc=subprocess.check_output(['/mnt/MECHA/Applications/Rhubarb-Lip-Sync-1.14.0-Linux/rhubarb','-q','-f','json',str(mono)])
        mono.unlink()
        cues=json.loads(proc)['mouthCues']
        anchors=np.zeros((721,5))
        for i in range(721):
            at=(i-frame)/24.
            if not 0<=at<len(x)/rate:continue
            cue=next((q for q in cues if q['start']<=at<q['end']),None)
            if not cue:continue
            v=x[max(0,int(at*rate)-900):int(at*rate)+901]
            strength=np.clip((np.sqrt(np.mean(v*v))-.003)*11,0,1)
            anchors[i]=np.array(shapes[cue['value']])*(.36+.64*strength)*min(1,strength*4)
        for lo,hi,role in roles:
            mask=(np.arange(721)/24>=frame/24+lo)&(np.arange(721)/24<frame/24+hi)
            mouth[role]+=gaussian_filter1d(anchors*mask[:,None],.60,axis=0)
    _,score=read(source/'X999_NightTransit.wav')
    # Ride music on long ramps under both takes so the carriage never falls silent.
    time=np.arange(n)/rate
    gain=np.interp(time,[0,1.45,2.23,8.6,9.55,28.85,29.35,30],
                        [1.,1.,.51,.51,.48,.48,.55,1.])
    bed=score.astype(float)/32768*gain[:,None]
    wav('X999_NoirBed',bed)
    wav('NightTransit_FinalMix',bed+speech)
    (source/'Carriage_Visemes.json').write_text(json.dumps({k:np.round(v,5).tolist() for k,v in mouth.items()},separators=(',',':')))
if __name__=='__main__':generate()
