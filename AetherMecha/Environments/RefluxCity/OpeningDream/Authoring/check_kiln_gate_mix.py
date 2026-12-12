"""Check the delivered score against the start of the recording and the edit points in Sequencer."""
import sys, json, subprocess
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,correlate,correlation_lags
root=Path(__file__).resolve().parents[1];s=root/'Source';out=Path('/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/CityPass01')
def get(folder,name):
 sr,a=wavfile.read(folder/(name+'.wav'));assert sr==48000
 return a.astype(np.float64)/32768.
def decoded(path):
 a=subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-map','0:a:0','-ar','12000','-ac','1','-f','f32le','-'])
 return np.frombuffer(a,np.float32)
def energy(a,t0,t1,rate=48000):return np.sqrt(np.mean(a[int(t0*rate):int(t1*rate)]**2,axis=0))
def db(a):return 20*np.log10(np.maximum(a,1e-10))
music=get(s,'SW_strangeWorld_Opening');wheel=get(s,'SW_KilnGate_Wheel');mix=get(s,'OpeningDream_Mix')
stems=music+wheel+get(s,'SW_RefluxBelow')+get(s,'SW_JayBreathing')
assert np.max(abs(mix-stems))<=2.1/32768 and np.max(abs(wheel[:int(52.48*48000)]))==0
dry=energy(wheel,52.48,52.63);wet=energy(wheel,53.25,53.43);assert dry[1]>dry[0] and wet[0]>wet[1] and wet.max()<dry.max()
source=decoded('/home/jasonr/Music/AetherMecha/strangeWorld.mp3')
stem=decoded(s/'SW_strangeWorld_Opening.wav')
align={}
for t in (2.5,14.6,36.7):
 k=int(t*12000);j=k+48000;a=source[k:k+14400];b=stem[j:j+14400]
 lag=int(correlation_lags(len(a),len(b))[np.argmax(correlate(a,b,method='fft'))]);assert lag==0 and np.corrcoef(a,b)[0,1]>.998
 align[str(t)]=lag
report={'source_head_delay_seconds':4,'source_and_score_alignment_samples_at_12k':align,'wheel_dry_rms_dbfs_LR':db(dry).round(1).tolist(),'wheel_return_rms_dbfs_LR':db(wet).round(1).tolist(),'wheel_strike_seconds':52.48,'echo_precedes_Jay_cut_by_seconds':.25}
if len(sys.argv)>1:
 old=get(Path(sys.argv[1]),'OpeningDream_Mix')
 def bass(a):
  return sosfilt(butter(4,[32,110],fs=48000,btype='bandpass',output='sos'),a[:21*48000].mean(axis=1))
 def compare(a):
  low=bass(a);return [float(db(energy(low,*q))) for q in [(6.4,7.6),(18.8,19.8)]]
 report['bass_rms_dbfs_old_new']=[list(np.round(x,1)) for x in [compare(old),compare(mix)]]
m=decoded(s/'OpeningDream_Mix.wav')
for movie in [out/'AetherMecha_Opening_Dream.mp4',out/'AetherMecha_Opening_Dream_Clean.mp4']:
 if not movie.exists():continue
 a=decoded(movie);cc=[]
 for t in (6,39.6,52.3,66):
  k=int(12000*t);v=m[k:k+14400];q=a[k:k+14400];rho=np.corrcoef(v,q)[0,1];assert rho>.997;cc.append(round(float(rho),6))
 report[movie.name+'_decoded_correlations']=cc
(s/'KilnGate_mix_verification.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))

