"""Lay the supplied city recording under the approved stereo score edit."""
from pathlib import Path
import subprocess,json
import numpy as np
from scipy.io import wavfile

source=Path('/home/jasonr/Downloads/City_Below_Stone_2026-11-29T212024.mp3')
out=Path(__file__).resolve().parents[1]/'Source'
rate,score=wavfile.read(out/'SW_strangeWorld_Opening.wav')
assert rate==48000 and score.shape==(75*rate,2) and score.dtype==np.int16
# The recording builds from near silence. Enter its first audible city bed.
source_in=13.
raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(source),'-ss',str(source_in),'-t','75','-ac','2','-ar',str(rate),'-f','f32le','-'])
bed=np.frombuffer(raw,np.float32).reshape(-1,2)
assert bed.shape==score.shape
seconds=np.arange(len(score))/rate
envelope=np.interp(seconds,[0,.48,3.6,6,17,30,39,45,55,63,72.9,75],[0,.94,.94,.73,.52,.43,.37,.38,.34,.37,.34,0])
ambient=np.rint(32767*bed*envelope[:,None]).astype(np.int16)
mix=score.astype(np.int32)+ambient
peak=np.abs(mix).max()/32768
assert peak<.99,peak
wavfile.write(out/'SW_CityBelowStone_Opening.wav',rate,ambient)
wavfile.write(out/'OpeningDream_Mix.wav',rate,mix.astype(np.int16))
(out/'music_edit.json').write_text(json.dumps({'source_in':0,'movie_music_in':4,'ambience_source':str(source),'ambience_source_in':source_in,'ambience_source_out':88,'recognition_cut':53.5,'first_bass_crest':7.22,'title_full_frame':1560,'edit_seconds':75,'fps':24,'mix_peak':peak},indent=2))
print('MIX_READY',peak)

