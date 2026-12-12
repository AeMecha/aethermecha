"""Prepare Jay's recording, its native mouth performance and the dialogue-over-music mix."""
import json, subprocess, sys
from pathlib import Path
import numpy as np
from scipy.io import wavfile

source = Path(__file__).resolve().parents[1] / 'Source'
folder = source / 'JayTrace'
folder.mkdir(exist_ok=True)
recording = Path('/home/jasonr/Documents/jay_troubleshoot.ogg')
voice_start = 5469
rate = 48000
samples_per_frame = 2000
words = "There's something wrong with this. This doesn't make any sense. Signal's coming through. Wait. Where is this packet stream coming from? This is outside of the network. What is going on?"
def decode(rate, channels, name):
    subprocess.run(['ffmpeg','-nostdin','-y','-v','error','-i',str(recording),'-ac',str(channels),'-ar',str(rate),str(name)], check=True)

def performance():
    sys.path.insert(0,str(source.parents[2]/'DreamsTunnel/Authoring'))
    import align_voice, sung_mouth, vocal_phones
    import re
    decode(16000,1,folder/'vocal.wav')
    models=Path.home()/'.cache/aethermecha/jay-dreams'
    if not (folder/'asr').exists():(folder/'asr').symlink_to(models/'asr',target_is_directory=True)
    guide=[[w,None,None,None,None] for w in re.findall("[A-Z']+",words.upper())]
    (folder/'sung_guide.json').write_text(json.dumps(guide))
    (folder/'face_curves.json').write_text('{}')
    align_voice.cache=align_voice.source=vocal_phones.cache=sung_mouth.source=folder
    align_voice.word_anchors()
    sung_mouth.refine()

def mix():
    # Duck the underlying release master for the entire thought, including the natural pauses.
    s0,base=wavfile.read(source/'Review_Mix.wav')
    snd=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-i',str(recording),'-ar','48000','-ac','2','-f','f32le','-'])
    vox=np.frombuffer(snd,'<f4').reshape(-1,2)
    assert s0==rate
    voice=(vox*.81*32767).round().astype('int16')
    wavfile.write(folder/'Jay_Troubleshoot.wav',rate,voice)
    n=int(np.ceil(len(voice)/samples_per_frame))
    knots=[]
    for start,end,lo,hi in [(5447,5483,1.,.105),(voice_start+n-3,6004,.105,1.)]:
        for f in sorted({start,end,*range(start,end,3)}):
            t=(f-start)/(end-start);knots.append([f,lo+(hi-lo)*t*t*(3-2*t)])
    start,end=knots[0][0],knots[-1][0]
    a,b=start*samples_per_frame,end*samples_per_frame
    gain=np.interp(np.arange(a,b)/samples_per_frame,*np.array(knots).T)
    pcm=base[a:b].astype('float64')*gain[:,None]
    offset=(voice_start-start)*samples_per_frame
    pcm[offset:offset+len(voice)]+=voice
    assert np.max(np.abs(pcm))<32767
    base[a:b]=pcm.round().astype('int16')
    wavfile.write(source/'Review_Mix_JayTrace.wav',rate,base)
    release=folder/'Review_Audio.m4a'
    subprocess.run(['ffmpeg','-nostdin','-y','-v','error','-i',str(source/'Review_Mix_JayTrace.wav'),'-c:a','aac','-b:a','320k',str(release)],check=True)
    checksum=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-i',str(release),'-c:a','copy','-f','hash','-hash','sha256','-'],text=True)
    (folder/'audio.sha256').write_text(checksum.strip().split('=')[-1]+'\n')
    (folder/'cue.json').write_text(json.dumps(dict(voice_start=voice_start,voice_frames=n,voice_samples=len(voice),duck_keys=knots,scene=[5454,6004],setup=[2819,2968]),indent=2))
if __name__=='__main__':
    mix()
    performance()
