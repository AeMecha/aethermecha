from pathlib import Path
import sys,subprocess
from PIL import Image
import numpy as np
import comparisons as review
r=review.root
# Output the exact frames used for the five stage reviews and the blueprint-facing cockpit panel.
for f in range(1,6):subprocess.run([sys.executable,str(Path(__file__).with_name('comparisons.py')),str(f)],check=True)
for folder,frame,name in [('Portrait',812,'EX47E_Lantern_Bay'),('Display',918,'EX47E_Thermal_Monitor')]:
 review.img(folder,frame).save(r/(name+'.jpg'),quality=96)
pages=[Image.open(r/f'EX47E_Review_{i}.jpg') for i in range(1,6)]+[Image.open(r/'EX47E_Silhouette.jpg')]
pages[0].save(r/'EX47E_Refinement_Review.pdf','PDF',save_all=True,append_images=pages[1:],resolution=135,quality=94,title='EX-47E — Lantern Bay / Design refinement')
out=r/'EX47E_Coolant.mp4';tmp=out.with_suffix('.partial.mp4')
enc=subprocess.Popen(['ffmpeg','-v','error','-nostdin','-y','-f','rawvideo','-s','1280x960','-r','24','-pix_fmt','rgb24','-i','pipe:0','-an','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709','-c:v','libx264','-crf','14','-preset','fast','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-movflags','+faststart',str(tmp)],stdin=subprocess.PIPE)
patches=[];steady=None
for i in range(840,912):
 im=np.asarray(review.img('Inspection',i));enc.stdin.write(im.tobytes());px=im[::8,::8,:].astype(float);hot=(px[:,:,0]>164)&(px[:,:,1]>42)&(px[:,:,1]<211)&(px[:,:,2]<79)
 steady=hot if steady is None else steady&hot;patches.append(px[:,:,1])
enc.stdin.close();assert enc.wait()==0
delta=np.max(patches,axis=0)-np.min(patches,axis=0)
assert np.sum(steady)>25 and np.percentile(delta[steady],75)>12,(np.sum(steady),np.max(delta[steady]))
tmp.replace(out);print('COOLANT VIDEO',len(patches),'frames; stable orange sample points',np.sum(steady),'IQR upper peak-to-trough intensity change',np.percentile(delta[steady],75),flush=True)
