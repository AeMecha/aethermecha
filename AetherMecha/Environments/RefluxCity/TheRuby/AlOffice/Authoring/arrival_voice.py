"""Fit Jay's existing visemes directly to his service-call dialogue."""
from pathlib import Path
import sys, json, subprocess
src=Path(__file__).resolve().parents[1]/'Source'
sys.path.insert(0,str(src.parents[2]/'DreamsTunnel/Authoring'))
import align_voice,sung_mouth,vocal_phones
takes=[('CheckIn','Yeah I should probably go check in with Al'),('Yeah','Yeah yeah'),('Check',"Oh fun yeah I'll go check it out")]
for name,words in takes:
    if sys.argv[1:] and name not in sys.argv[1:]:continue
    if name=='CheckIn':
        # Keep the complete recording, including the breath and tail.
        import numpy as np
        from scipy.io import wavfile
        from scipy import signal
        from scipy.ndimage import gaussian_filter1d
        original=Path.home()/'Documents/checkinwithAL.ogg'
        pcm=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(original),'-ac','1','-ar','48000','-f','f32le','-']),'<f4')
        sr=48000
        clock=np.arange(len(pcm))/sr
        pcm=signal.sosfiltfilt(signal.butter(2,55,fs=sr,btype='highpass',output='sos'),pcm)
        # A sharp affricate near the end jumps above the neighbouring syllables.
        # Reduce its upper band only, with soft attack and release.
        upper=signal.sosfiltfilt(signal.butter(3,1800,fs=sr,btype='highpass',output='sos'),pcm)
        power=np.sqrt(np.maximum(0,gaussian_filter1d(upper**2,200)))
        amount=np.clip((20*np.log10(np.maximum(power,1e-8))+43)/12,0,1)
        late=np.interp(clock,[0,2.18,2.26,2.46,2.56],[0,0,1,1,0])
        pcm-=upper*late*amount*.54
        # Ride the quieter “with Al” up gently under the last sustained vowel.
        ride=np.clip((clock-2.58)/.40,0,1)
        pcm*=1.+.59*ride*ride*(3.-2.*ride)
        # Feather only residual room noise after the last voiced sound.
        tail=np.clip((clock-3.285)/(clock[-1]-3.285),0,1)
        pcm*=.5+.5*np.cos(np.pi*tail)
        gain=min(.80/max(abs(pcm)),.15/np.sqrt(np.mean(pcm[abs(pcm)>.027]**2)))
        wavfile.write(src/'CheckIn.wav',48000,np.round(pcm*gain*32767).astype('int16'))
    work=src/'Arrival'/name
    work.mkdir(exist_ok=True)
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(src/(name+'.wav')),'-ac','1','-ar','16000',str(work/'vocal.wav')],check=True)
    if not (work/'asr').exists():(work/'asr').symlink_to(src/'Mouth/asr')
    guide=[[w,None,None,None,None] for w in words.upper().split()]
    if name=='CheckIn':
        # The first syllable after the edited silence belongs to “I should”.
        # Give the quiet diphthong an onset so it cannot attach to “Yeah”.
        guide[1][3:]=[1.51,1.61]
    (work/'sung_guide.json').write_text(json.dumps(guide))
    (work/'face_curves.json').write_text('{}')
    align_voice.cache=align_voice.source=vocal_phones.cache=sung_mouth.source=work
    align_voice.word_anchors()
    sung_mouth.refine()
