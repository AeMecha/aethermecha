"""Finish the 4K Azure Gate negative with the original shot-specific ACES display transform."""
import os
import subprocess as sp
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root.parent/'OpeningDream/Authoring/Finish'))
from grade import graded
rgbargs=['-pix_fmt','rgb48le','-s','3840x1608','-r','24','-f','rawvideo','-i','-']
tags=['-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709','-color_range','tv']
def ff(*args):
 sp.run(['ffmpeg','-y','-nostdin','-v','error',*map(str,args)],check=True)
def grade_frame(i,folder):
 f=folder/f'{i:06}.exr'
 for _ in range(1800):
  if f.exists() and time.time()-f.stat().st_mtime>2:break
  time.sleep(1)
 else:raise FileNotFoundError(f)
 im=graded(f)
 return np.rint(np.clip(im,0,1)*65535).astype('<u2')
def finish(work):
 folder=root/'Pickups/Glass';out=work/'glass-4k.mp4'
 command=['ffmpeg','-nostdin','-loglevel','error','-y',*rgbargs,'-filter_threads','4','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p','-c:v','libx264','-threads','10','-preset','fast','-crf','14',*tags,'-movflags','+faststart',str(out)]
 p=sp.Popen(command,stdin=sp.PIPE)
 with ThreadPoolExecutor(2) as pool:
  pending=[]
  for i in range(966,1284):
   pending.append(pool.submit(grade_frame,i,folder))
   if len(pending)>=4:p.stdin.write(pending.pop(0).result().data)
  for item in pending:p.stdin.write(item.result().data)
 p.stdin.close();assert p.wait()==0
 ff('-i',out,'-vf','scale=1920:804:flags=lanczos,pad=1920:1080:0:138','-an','-c:v','libx264','-threads','8','-crf','13','-g','24',*tags,work/'glass-1080.mp4')
 city=root.parents[2]/'Renders/RefluxCity'
 folder=city/'OpeningDream/AzureGate'
 bak=city/'Versions/Continuous_Story_First_Assembly'
 for name in ['Azure_Gate_Departure','AetherMecha_Opening_Dream']:
  src=folder/(name+'.mp4')
  if not (bak/src.name).exists():os.link(src,bak/src.name)
  stage=work/('new-'+src.name)
  if name=='Azure_Gate_Departure':
   ff('-i',out,'-i',bak/src.name,'-map','0:v','-map','1:a','-c','copy','-movflags','+faststart',stage)
  else:
   ff('-threads','8','-i',bak/src.name,'-i',out,'-filter_complex_threads','3','-filter_complex','[0:v]split=2[a][b];[a]trim=end_frame=966,setpts=PTS-STARTPTS[l];[b]trim=start_frame=1284,setpts=PTS-STARTPTS[r];[l][1:v][r]concat=n=3:v=1:a=0[v]','-map','[v]','-map','0:a','-c:v','libx264','-threads','12','-crf','15','-preset','fast',*tags,'-c:a','copy','-movflags','+faststart',stage)
 print('GLASS FINISH READY',flush=True)
if __name__=='__main__':finish(Path(sys.argv[1]))
