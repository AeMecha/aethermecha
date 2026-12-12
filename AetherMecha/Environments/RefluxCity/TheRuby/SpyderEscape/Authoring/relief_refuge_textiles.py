"""Reuse original facial linework and tailor both wardrobes on the VRoid UVs."""
from pathlib import Path
import io,numpy as np
from PIL import Image
from relief_refuge_vrm import Model
D=Path(__file__).resolve().parents[1]/'Source/Relief'
for who,prefix in [('Sample2','Wren'),('Sample3','Sera')]:
 m=Model(who);clean=Model('Sample2')
 for i in range(16):
  source=clean if i in (7,9) else m
  im=Image.open(io.BytesIO(source.image(i))).convert('RGBA');im.thumbnail((2048,2048));a=np.array(im);rgb=a[:,:,:3].astype('float32')/255
  l=rgb@np.array([.23,.63,.14],dtype='float32');y,x=np.indices(l.shape,dtype='float32');u=x/l.shape[1];v=y/l.shape[0]
  if i==5:
   # Source maps place both irises on the same horizontal band. Preserve their authored contours.
   alpha=a[:,:,3];xx=((u%0.5)-.25)/.111;yy=(v-.508)/.251;rr=np.sqrt(xx*xx+yy*yy);angle=np.arctan2(yy,xx)
   rays=.5+.5*np.sin(angle*94+3.4*np.sin(angle*19)+rr*12);edge=np.clip((1.03-rr)*5,0,1);pupil=np.clip((rr-.265)*14,0,1)
   h=(.28+.42*rays+.25*np.sin(rr*39+angle*4)**2)*(.74+.26*yy)*edge*pupil
   low=np.array([.14,.046,.016]) if prefix=='Sera' else np.array([.027,.094,.16])
   hot=np.array([1.0,.54,.09]) if prefix=='Sera' else np.array([.36,.91,1.0])
   fine=.66+.34*np.sin(angle*151.+rr*16.)**2
   ring=np.exp(-((rr-.53)/.12)**2)*.16*edge
   rgb=low+(h*fine+ring)[:,:,None]*hot
  if i in (7,9):
   # Pigment remains visible under the mixed sodium and steel practicals.
   rgb*=np.array([.84,.77,.73]) if prefix=='Sera' else [.87,.81,.79]
  if i==10:
   weave=.018*np.sin(x*1.78)*np.sin(y*1.27)+.012*np.sin((x+y)*1.93)
   if prefix=='Wren':
    a[:,:,3]=255
    neutral=rgb.max(2)-rgb.min(2)<.16
    rgb=np.array([.29,.044,.072])+np.clip(.58*l+.10*neutral+weave,0,1)[:,:,None]*[.44,.088,.10]
   else:
    seam=(rgb[:,:,1]-rgb[:,:,0]>.25)*.045
    rgb=np.array([.065,.071,.081])+np.clip(.075*l+.44*seam+.60*weave,0,.14)[:,:,None]*[.46,.48,.55]
    a[:,:,3]=255
  if i>=12:
   h=.34*l+.045*np.sin(x*2.8+np.sin(y*.016))
   rgb=np.array([.045,.034,.039])+(h[:,:,None]*([.70,.43,.29] if prefix=='Wren' else [.22,.21,.23]))
  if i==9 and prefix=='Sera':
   # The visible face and hands retain skin shading; sleeves and leggings are separate sections.
   pass
  a[:,:,:3]=np.uint8(np.clip(rgb,0,1)*255);Image.fromarray(a).save(D/f'T_{prefix}_{i:02}.png')
