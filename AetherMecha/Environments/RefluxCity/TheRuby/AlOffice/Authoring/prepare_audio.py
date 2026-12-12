from pathlib import Path
import subprocess, sys, json, re
import numpy as np
from scipy.io import wavfile
from scipy import signal
S=Path(__file__).resolve().parents[1]/'Source'
def read(path):
 return np.frombuffer(subprocess.check_output(['ffmpeg','-nostdin','-v','error','-i',str(path),'-ac','1','-ar','48000','-f','f32le','-']),'<f4')
docs=Path.home()/'Documents'
for name,file in [('Al','Al_speech_1.mp3'),('Yeah','Jay_yeahyeah.ogg'),('Check','Jay_checkitout.ogg')]:
 x=read(docs/file)
 # Keep the full sample range and dynamics. Give each line intentional dialogue headroom.
 gain=min(.80/max(abs(x)),.15/np.sqrt(np.mean(x[np.abs(x)>.027]**2)))
 wavfile.write(S/(name+'.wav'),48000,np.round(x*gain*32767).astype('int16'))
m=read(Path.home()/'Music/AetherMecha/TheRuby_1.mp3')[48*48000:69*48000].copy()
m=signal.sosfilt(signal.butter(3,510,btype='low',fs=48000,output='sos'),m)
m=m*.010/max(.0001,np.sqrt(np.mean(m**2)));m[:4800]*=np.linspace(0,1,4800)
wavfile.write(S/'ThroughDoor.wav',48000,(m*32767).astype('int16'))
work=S/'Mouth';work.mkdir(exist_ok=True)
subprocess.run(['ffmpeg','-y','-v','error','-i',str(docs/'Al_speech_1.mp3'),'-ac','1','-ar','16000',str(work/'vocal.wav')],check=True)
sys.path.insert(0,str(S.parents[2]/'DreamsTunnel/Authoring'))
import align_voice,sung_mouth,vocal_phones
if not (work/'asr').exists():(work/'asr').symlink_to(Path.home()/'.cache/aethermecha/jay-dreams/asr')
words="Whoa wait did you skip breakfast you know you should be eating your tofu hey did you check out that hologram on the dance floor Chuck says it's been acting up probably just needs a reboot"
(work/'sung_guide.json').write_text(json.dumps([[w,None,None,None,None] for w in re.findall("[A-Z']+",words.upper())]))
(work/'face_curves.json').write_text('{}')
align_voice.cache=align_voice.source=vocal_phones.cache=sung_mouth.source=work
align_voice.word_anchors();sung_mouth.refine()
