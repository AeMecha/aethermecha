"""Validate the delivered bitstream, the camera seam, first frame, title match and reveal edit."""
from pathlib import Path
import json,subprocess
import numpy as np
from PIL import Image, ImageFilter
root=Path(__file__).resolve().parents[1];out=Path('/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/NeonWard')
before=out.parent/'KilnGate'
frames=1800;details={}
def video(path):
 raw=subprocess.check_output(['ffmpeg','-loglevel','error','-xerror','-threads','8','-i',str(path),'-an','-vf','scale=144:60:flags=area,format=rgb24','-f','rawvideo','-'])
 return np.frombuffer(raw,np.uint8).reshape(-1,60,144,3)
def av(path):
 data=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(path)]))['streams']
 v,a=data;return [v['width'],v['height'],v['avg_frame_rate'],int(v['nb_frames']),float(a['duration'])]
def peak(a,lo,hi):
 return max(float(np.abs(a[i].astype('int16')-a[i-1]).mean()) for i in range(lo,hi+1))
master=out/'AetherMecha_Opening_Dream.mp4';clip=out/'Reflux_City_Reveal.mp4'
assert av(master)==[1920,804,'24/1',1800,75.] and av(clip)==[1920,804,'24/1',1008,42.]
old=video(before/master.name);fixed=video(master)
details['encoded_frame_delta_29_to_30_old_new']=[round(peak(q,696,720),3) for q in (old,fixed)]
assert details['encoded_frame_delta_29_to_30_old_new'][0]>15 and details['encoded_frame_delta_29_to_30_old_new'][1]<3.
details['first_frame_peak_rgb']=int(fixed[0].max());assert fixed[0].max()<4
jumps=[]
for i in range(1,len(fixed)-1):
 if i in (227,228,503,504,791,792,1079,1080,1283,1284,1439,1440):continue
 d1=peak(fixed,i,i);d2=peak(fixed,i+1,i+1);around=float(np.abs(fixed[i+1].astype('int16')-fixed[i-1]).mean())
 if min(d1,d2)>max(5.2,2.45*around):jumps.append(i)
details['isolated_noncut_flash_frames']=jumps;assert not jumps,jumps
excerpt=video(clip)
err=float(np.abs(excerpt.astype('int16')-fixed[792:].astype('int16')).mean())
assert err<2.,err;details['reveal_mean_RGB_difference_after_encode']=round(err,3)
def resized(p):
 return np.asarray(Image.open(p).convert('RGB').resize((480,201),Image.Resampling.LANCZOS)).astype(float)
for name,folder in [('Title','FramesReview'),('Clean','FramesCleanTail')]:
 path=out/('Reflux_City_'+name+'.png')
 with Image.open(path) as im:assert im.size==(3840,1608)
 x=resized(path);y=resized(out/folder/'001680.jpeg')
 delta=float(abs(x-y).mean());details[name+'_still_to_movie_delta']=round(delta,3)
 assert delta<13,(name,delta)
# Inspect material and rendering diagnostics from the final build.
log=(out/'Render_Review.log').read_text(errors='replace')
findings=[s for s in log.splitlines() if any(tag in s for tag in ('missing usage flag','Failed to compile Material','LogMovieRenderPipeline: Error:','LogStreaming: Error:'))]
assert not findings,findings
details['renderer_material_or_pipeline_errors']=len(findings)
(root/'Source/city_movie_verification.json').write_text(json.dumps(details,indent=2));print(details)

