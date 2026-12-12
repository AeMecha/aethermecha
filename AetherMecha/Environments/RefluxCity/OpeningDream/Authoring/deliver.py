"""Encode both review versions from native frames, mux the same sample-accurate mix, and verify outputs."""
from pathlib import Path
import subprocess,json, tempfile,os,shutil
from PIL import Image
root=Path(__file__).resolve().parents[1]
out=Path('/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/BoardingBay')
N=1992
master=out/'FramesReview';tail=out/'FramesCleanTail'
# Use the four-temporal-sample takes for moving glass and the forest dolly.
# Each override begins and ends on an edit, including the untouched alarm cut.
for kind,lo,hi in [('Loader',657,966),('PlatformPerformance',1080,1284),('ForestLook',1848,1944)]:
 folder=out/('Frames'+kind)
 if folder.is_dir():
  for frame in range(lo,hi):
   name=f'{frame:06d}.jpeg';src=folder/name
   with Image.open(src) as im:assert im.size==(3840,1608),src
   shutil.copy2(src,master/name)
for folder,start in [(master,0),(tail,1440)]:
 for i in range(start,1776 if folder==tail else N):
  path=folder/f'{i:06d}.jpeg';assert path.stat().st_size>1300,path
with tempfile.TemporaryDirectory(prefix='OpeningDreamClean-',dir=out) as tmp:
 clean=Path(tmp)
 for i in range(N):
  source=tail if 1440<=i<1776 else master
  os.link(source/f'{i:06d}.jpeg',clean/f'{i:06d}.jpeg')
 for folder,name in [(master,'AetherMecha_Opening_Dream'),(clean,'AetherMecha_Opening_Dream_Clean')]:
  dest=out/(name+'.mp4');stage=out/(name+'.partial.mp4')
  subprocess.run(['ffmpeg','-nostdin','-y','-loglevel','error','-framerate','24','-i',str(folder/'%06d.jpeg'),'-i',str(root/'Source'/'OpeningDream_CanopySeal_Mix.wav'),'-map','0:v:0','-map','1:a:0','-t','83','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-threads','12','-preset','fast','-crf','16','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','aac','-b:a','320k','-ar','48000','-metadata','title='+name.replace('_',' '),'-movflags','+faststart',str(stage)],check=True)
  info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(stage)]));v,a=info['streams']
  assert (v['width'],v['height'],v['avg_frame_rate'],int(v['nb_frames']))==(3840,1608,'24/1',1992)
  assert abs(float(a['duration'])-83)<.003 and a['channels']==2
  assert subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(stage),'-f','null','-']).returncode==0
  stage.replace(dest);print('Verified',dest,flush=True)
 still=out/'FramesCityStill'/'001680.png'
 if still.exists():shutil.copyfile(still,out/'Reflux_City_Clean.png')

