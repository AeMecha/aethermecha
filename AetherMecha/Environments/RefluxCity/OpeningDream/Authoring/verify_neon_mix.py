"""Prove the delivered soundtrack comes from the current two stems and the supplied recording."""
from pathlib import Path
import json,subprocess
import numpy as np
from scipy.io import wavfile
root=Path(__file__).resolve().parents[1];src=root/'Source'
out=Path('/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/NeonWard')
info=json.loads((src/'music_edit.json').read_text())
def wav(n):
 sr,v=wavfile.read(src/(n+'.wav'));assert sr==48000 and v.shape==(3600000,2);return v.astype(np.int32)
def decoded(path):
 data=subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-map','0:a:0','-ar','12000','-ac','1','-f','f32le','-'])
 return np.frombuffer(data,np.float32)
score=wav('SW_strangeWorld_Opening');bed=wav('SW_CityBelowStone_Opening');mix=wav('OpeningDream_Mix')
assert np.array_equal(mix,score+bed)
orig=decoded(info['ambience_source']);edited=decoded(src/'SW_CityBelowStone_Opening.wav')
corr=[]
for t in (1.5,3.,7.,21.,40.,52.48,53.25,69.):
 k=int(t*12000);off=int(info['ambience_source_in']*12000)
 v=orig[k+off:k+off+3000];a=edited[k:k+3000]
 c=float(np.corrcoef(a,v)[0,1]);assert c>.998,c
 corr.append(round(c,5))
master=decoded(src/'OpeningDream_Mix.wav');report={}
for name in ['AetherMecha_Opening_Dream','AetherMecha_Opening_Dream_Clean']:
 movie=decoded(out/(name+'.mp4'));vals=[]
 for t in (2,12,40,52.48,53.25,70):
  i=int(t*12000);rho=float(np.corrcoef(movie[i:i+12000],master[i:i+12000])[0,1])
  assert rho>.996,(t,rho);vals.append(round(rho,5))
 report[name]=vals
(src/'Neon_mix_verification.json').write_text(json.dumps({'source_offset_s':info['ambience_source_in'],'source_alignment_correlations':corr,'decoded_movie_correlations':report,'peak_dbfs':round(20*np.log10(abs(mix).max()/32768),2)},indent=2));print('NEON_MIX_VERIFIED',report)

