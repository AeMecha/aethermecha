"""Frame-lock two independently photographed locations in a widescreen diptych."""
import json,os,subprocess,sys,time,threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np,cv2
D=Path(__file__).resolve().parents[1];src=D/'Source';previous=D.parent/'DistantSoulUndergrowth'
sys.path.insert(0,str(previous/'Authoring'));from songbook import optional_captions
root=Path('/mnt/MECHA/AetherMecha/Renders/DistantSoul');plates=root/'Counterpoint/Plates';count=json.loads((src/'cut.json').read_text())['frames'];W,H=2560,1080;fps=24
# The separator eases toward the listening performer at handoffs. The chorus
# holds an equal view as the voices exchange short phrases within the same bar.
balance=[(0,.52),(7,.55),(16,.48),(28,.52),(57,.47),(66.6,.575),(79.8,.50),(84.6,.575),(97.4,.50),(106.5,.423),(138,.48),(153,.52),(161.8,.575),(176.4,.427),(199.8,.567),(210.0,.427),(220,.5),(258,.5),(272,.535),(277.3,.55),(280.8,.46),(284,.545),(286.6,.432),(303.8,.47),(307.6,.425),(311.3,.49),(319.75,.5)]
def seam(t):
 value=balance[0][1]
 for (a,p),(b,q) in zip(balance,balance[1:]):
  if t<b-1.0:break
  w=np.clip((t-b+1.0)/1.9,0,1);w=w*w*(3.-2*w);value=p+(q-p)*w
 return round(W*value)
def frame(i):
 t=i/fps;center=seam(t);w1=center-3;w2=W-center-3
 im=np.empty((H,W,3),np.uint8)
 for name,w,offset in [('Tunnel',w1,0),('Forest',w2,center+3)]:
  file=plates/name/f'{i:06d}.jpeg'
  for attempt in range(1200):
   if file.exists():
    with file.open('rb') as f:
     try:
      f.seek(-2,2)
      if f.read(2)==bytes((255,217)):break
     except OSError:pass
   time.sleep(.2)
  else:raise TimeoutError(file)
  image=cv2.imread(str(file));assert image is not None and image.shape==(1080,1664,3),(i,name)
  left=(1664-w)//2;im[:,offset:offset+w]=image[:,left:left+w]
 im[:,center-3:center+3]=(14,10,15)
 for j in range(4):
  f=.92+.02*j;im[:,center-4-j]=(im[:,center-4-j]*f).astype(np.uint8);im[:,center+3+j]=(im[:,center+3+j]*f).astype(np.uint8)
 fade=min(1.,(i+1)/23.,(count-1-i)/17.)
 if fade<1:im=cv2.convertScaleAbs(im,alpha=fade)
 return im
def encode():
 cv2.setNumThreads(1);work=plates.parent;work.mkdir(parents=True,exist_ok=True);tmp=work/'.Counterpoint-encoding.mp4';out=root/'Distant_Soul_Counterpoint.mp4'
 old=root/'Distant_Soul_Undergrowth_Cut.mp4'
 info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_chapters','-of','json',old]))
 chapters=src/'chapters.ffmeta'
 chapters.write_text(';FFMETADATA1\n'+''.join(f"[CHAPTER]\nTIMEBASE=1/1000\nSTART={round(1000*float(c['start_time']))}\nEND={round(1000*float(c['end_time']))}\ntitle={c['tags']['title']}\n" for c in info['chapters']))
 songbook=previous/'Source/Distant_Soul.srt'
 args=['ffmpeg' ,'-v','error','-nostdin','-y','-f','rawvideo','-pix_fmt','bgr24','-s','2560x1080','-r','24','-i','-','-i',str(old),'-f','ffmetadata','-i',str(chapters),'-i',str(songbook),'-map','0:v','-map','1:a:0','-map','3:s:0','-map_chapters','2','-map_metadata','2','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-preset','fast','-crf','17','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','copy','-c:s','mov_text','-metadata:s:s:0','language=eng','-metadata:s:s:0','handler_name=Lyrics — Jay and Lhaeira','-disposition:s:0','0','-metadata','title=Distant Soul — Counterpoint','-metadata','artist=jasonreek','-movflags','+faststart',str(tmp)]
 proc=subprocess.Popen(args,stdin=subprocess.PIPE,bufsize=1024*1024)
 try:
  with ThreadPoolExecutor(max_workers=4) as pool:
   from collections import deque
   pending=deque(pool.submit(frame,i) for i in range(7))
   for i in range(count):
    im=pending.popleft().result()
    if i+7<count:pending.append(pool.submit(frame,i+7))
    proc.stdin.write(memoryview(im))
    if i and i%1200==0:print('Picture',i,count,flush=True)
  proc.stdin.close();assert proc.wait()==0
 except BaseException:
  proc.kill();proc.wait();raise
 optional_captions(tmp);tmp.replace(out);print(out,flush=True)
if __name__=='__main__':encode()
