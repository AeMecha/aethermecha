"""Conform the editor's sample-accurate cues into the stereo review and check decoded media."""
from pathlib import Path
import sys,subprocess,json,tempfile
import numpy as np
from scipy.io import wavfile
from scipy.signal import correlate
S=Path(__file__).resolve().parents[1]/'Source'
out=Path('/mnt/MECHA/AetherMecha/Renders/RefluxCity/TheRuby/AlOffice');frames=out/'Frames'
cue=json.loads((S/'cues.json').read_text());fps=cue['display_rate'];sr=cue['sample_rate'];length=cue['end_frame']*sr//fps
assert all((frames/f'{i:06d}.jpeg').is_file() for i in range(cue['end_frame']))
mix=np.zeros((length,2),dtype=np.float64)
ptr=np.arange(length);switch=(ptr-cue['camera_cut']*sr/fps)/(sr*.055)
k=np.clip(switch+.5,0.,1.);k=k*k*(3.-2.*k)
stem={}
for name,start,stop,gain in cue['tracks']:
    rate,sig=wavfile.read(S/(name+'.wav'));assert rate==sr
    sig=sig[:stop-start].astype(float)/32768;assert len(sig)==stop-start
    if name=='ThroughDoor':
        end_jay=cue['tracks'][2][2];sig[end_jay:]*=np.linspace(1.,0.,len(sig)-end_jay)
    # Front-left desk in the doorway shot, centered on the reverse. The voice
    # behind the listener folds into stereo separately from the through-door music.
    if name=='Al':
        pan=np.column_stack((.83-.13*k,.63+.09*k))[start:stop]
    elif name=='ThroughDoor':pan=np.array([.59,.75])
    else:pan=np.array([.68,.78])
    mix[start:stop]+=sig[:,None]*gain*pan;stem[name]=sig
peak=abs(mix).max();assert .23<peak<.99,peak
master=out/'Al_Office_48k.wav';wavfile.write(master,sr,(mix*32767).round().astype('<i2'))
file=out/'Al_Office.mp4';temp=out/'Al_Office.staging.mp4'
subprocess.run(['ffmpeg','-y','-hide_banner','-loglevel','error','-framerate',str(fps),'-start_number','0','-i',str(frames/'%06d.jpeg'),'-i',str(master),'-map','0:v:0','-map','1:a:0','-frames:v',str(cue['end_frame']),'-c:v','libx264','-preset','fast','-crf','17','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart',str(temp)],check=True)
stats=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,nb_frames,width,height,duration,sample_rate,channels','-of','json',str(temp)]))['streams']
assert (stats[0]['width'],stats[0]['height'],int(stats[0]['nb_frames']))==(1920,1080,cue['end_frame']) and abs(float(stats[1]['duration'])-length/sr)<.05,stats
audio=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(temp),'-map','0:a:0','-ac','1','-ar',str(sr),'-f','f32le','-']),'<f4')
checks=[]
for name,start,stop,g in cue['tracks'][:3]:
    for t in {'Al':[.65,4.2,9.15,13.2],'Yeah':[.24,.68],'Check':[.12,.59,2.25,2.87]}[name]:
        clip=stem[name][round(t*sr):round((t+.40)*sr)];expected=start+round(t*sr);lo=expected-420;hi=expected+len(clip)+420
        off=int(correlate(audio[lo:hi],clip,'valid',method='fft').argmax())+lo;coef=np.corrcoef(audio[off:off+len(clip)],clip)[0,1]
        checks.append([name,t,off-expected,round(float(coef),3)]);assert abs(off-expected)<10 and coef>.82,checks
subprocess.run(['ffmpeg','-v','error','-i',str(temp),'-f','null','-'],check=True)
report={'streams':stats,'cross_correlation_against_voice_stems':checks,'peak_dbfs':round(float(20*np.log10(peak)),2),'source':'native camera frames and stereo conform of four timed Sequencer stems'}
(S/'review_verification.json').write_text(json.dumps(report,indent=2));temp.replace(file)
print(file,report)
