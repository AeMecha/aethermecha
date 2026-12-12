"""Verify the published conform, untouched GOPs, sync at each performance, and render a review index."""
from pathlib import Path
import json, subprocess as sp, sys
import numpy as np
from PIL import Image, ImageDraw
from story_finish import SOURCE, TITLE, work, gops, final_frame, N, skipped, CUTS
from border_publish import chapters, info, frames, payloads
film=work/TITLE
def validate():
 metadata=info(film);assert frames(film)==14587
 assert chapters(film)==[(final_frame(f),s) for f,s in chapters(SOURCE)]
 assert abs(float(metadata['streams'][1]['duration'])-14587/24)<.001
 # Decode through every title, image seam and AV1 sequence header.
 sp.run(['ffmpeg','-v','error','-xerror','-threads','10','-i',str(film),'-map','0:v:0','-map','0:a:0','-f','null','-'],check=True)
 original=iter(payloads(SOURCE,'video'));edit=iter(payloads(film,'video'));unchanged=0
 for a,b,groups in gops():
  for f in range(a,b):
   old=next(original)
   if skipped(f):continue
   new=next(edit);assert round(new.pts*new.time_base*24)==final_frame(f)
   if groups is None:
    assert bytes(old)==bytes(new),(a,f);unchanged+=1
 assert len(list(edit))==24 and not list(original)
 def pcm(path,i):
  raw=sp.check_output(['ffmpeg','-v','error','-ss',str(i/24),'-i',str(path),'-t','0.65','-map','0:a:0','-ar','48000','-ac','2','-f','f32le','-'])
  return np.frombuffer(raw,'<f4')
 corrs=[]
 for i in (2029,2360,2505,3172,3974,5248,5853,8372,8455,9816,11030,12091,13189,13520,14475,14556):
  corr=float(np.corrcoef(pcm(SOURCE,i),pcm(film,final_frame(i)))[0,1])
  assert corr>.97,(i,corr)
  corrs.append([i,round(corr,5)])
 print('QC',json.dumps(dict(frames=frames(film),copied_picture_packets=unchanged,chapters=len(chapters(film)),audio_correlations=corrs)),flush=True)
def sheets():
 ids=[155,175,500,962,1249,1560,2509,2742,2829,3136,3850,4020,5195,5516,5530,5880,6210,6637,6650,6653,6667,7557,7654,7889,8369,8389,8408,8421,8720,8819,9358,9364,9744,9799,9840,9897,10166,10234,10315,10996,11004,11455,11494,12065,12278,12425,12437,12520,13069,13217,13265,13511,13564,13575,13587,13916,13925,13932,13946,14276,14323,14537,14558,14635,14665]
 sel=sorted(set(final_frame(i) for i in ids));expr="select='"+'+'.join('eq(n,%d)'%i for i in sel)+"',scale=320:180"
 raw=sp.check_output(['ffmpeg','-v','error','-threads','8','-i',str(film),'-an','-vf',expr,'-fps_mode','vfr','-pix_fmt','rgb24','-f','rawvideo','-'])
 imgs=np.frombuffer(raw,'uint8').reshape(-1,180,320,3);assert len(imgs)==len(sel)
 for n in range(0,len(sel),16):
  panel=Image.new('RGB',(320*4,201*4));pen=ImageDraw.Draw(panel)
  for j,(idx,img) in enumerate(zip(sel[n:n+16],imgs[n:n+16])):
   x=j%4*320;y=j//4*201;panel.paste(Image.fromarray(img),(x,y));pen.text((x+3,y+181),f'{idx//1440}:{(idx//24)%60:02d}.{idx%24:02d}   source {ids[n+j]}')
  panel.save(work/f'validate-{n//16}.jpg',quality=92)
if __name__=='__main__':validate();sheets()
