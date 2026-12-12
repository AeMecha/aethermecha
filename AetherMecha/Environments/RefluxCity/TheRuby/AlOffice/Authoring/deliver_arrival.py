"""Encode the native frames and conform the dialogue and ambience stems against the saved sample cues."""
from pathlib import Path
import json,subprocess
from office_picture_edit import sound_name
import numpy as np
from scipy.io import wavfile
from scipy.signal import correlate
S=Path(__file__).resolve().parents[1]/'Source/Arrival'
out=Path('/mnt/MECHA/AetherMecha/Renders/RefluxCity/TheRuby/AlOffice');frames=out/'BreakfastFrames'
cue=json.loads((S/'cues.json').read_text());count=cue['end_frame'];rate=48000
assert all((frames/f'{i:06d}.jpeg').is_file() for i in range(count))
mix=np.zeros((count*2000,2));voices={}
for name,start,stop,amp in cue['tracks']:
    p=S.parent/(name+'.wav') if name in ('CheckIn','Al','Yeah','Check') else S/(sound_name(name)+'.wav')
    sr,signal=wavfile.read(p);assert sr==rate and len(signal)==stop-start
    pcm=signal.astype('float64')/32768
    if name in ('CheckIn','Al','Yeah','Check'):voices[name]=(start,pcm)
    if pcm.ndim==1:
        pan={'CheckIn':(.76,.76),'Al':(.77,.70),'Yeah':(.72,.79),'Check':(.72,.79),'RackFans':(.81,.69)}[name]
        pcm=pcm[:,None]*pan
    mix[start:stop]+=amp*pcm
peak=np.abs(mix).max();assert .25<peak<.99
file=out/'The_Ruby_Service_Call_Breakfast.mp4';staging=out/'The_Ruby_Service_Call_Breakfast.staging.mp4';wav=out/'Service_Call_Breakfast_48k.wav'
wavfile.write(wav,rate,np.rint(mix*32767).astype('<i2'))
subprocess.run(['ffmpeg','-v','error','-y','-framerate','24','-i',str(frames/'%06d.jpeg'),'-i',str(wav),'-map','0:v:0','-map','1:a:0','-c:v','libx264','-preset','fast','-crf','17','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','aac','-b:a','256k','-t',str(count/24),'-movflags','+faststart',str(staging)],check=True)
stats=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,nb_frames,width,height,duration,sample_rate,channels','-of','json',str(staging)]))['streams']
assert (stats[0]['width'],stats[0]['height'],int(stats[0]['nb_frames']))==(1920,1080,count) and abs(float(stats[1]['duration'])-count/24)<.03
def read_pcm(file):
    return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(file),'-map','0:a:0','-ac','1','-ar','48000','-f','f32le','-']),'<f4')
audio=read_pcm(staging);checks=[]
mix_match=float(np.corrcoef(audio[:len(mix)],mix.mean(axis=1))[0,1]);assert mix_match>.995
for name,points in {'CheckIn':[.145,1.65,2.27,2.91],'Al':[.40,2.50,4.2,9.15,13.2],'Yeah':[.35,.93],'Check':[.20,.58,2.25,2.87]}.items():
    start,src=voices[name]
    for point in points:
        k=round(point*rate);snippet=src[k:k+19200];expected=start+k;lo=expected-420
        off=lo+int(correlate(audio[lo:expected+len(snippet)+420],snippet,'valid',method='fft').argmax());coef=np.corrcoef(audio[off:off+len(snippet)],snippet)[0,1]
        checks.append([name,point,off-expected,round(float(coef),3)]);assert abs(off-expected)<10 and coef>.90,checks
subprocess.run(['ffmpeg','-v','error','-i',str(staging),'-f','null','-'],check=True)
(S/'review.json').write_text(json.dumps(dict(streams=stats,voice_correlations=checks,decoded_mix_correlation=mix_match,peak_dbfs=round(20*np.log10(peak),2)),indent=2))
staging.replace(file)
print('REVIEW_VERIFIED',file,stats)
