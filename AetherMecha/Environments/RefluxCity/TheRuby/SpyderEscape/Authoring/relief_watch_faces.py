"""Weather the workshop VRoid face maps in their original UV layout."""
from pathlib import Path
from PIL import Image,ImageFilter
import numpy as np
D=Path(__file__).resolve().parents[1]/'Source/Relief';root=Path('/mnt/MECHA/AetherMecha/Characters')
for i,(variant,base) in enumerate([('Iron','Ryder'),('Ash','Chuck'),('Flint','Ryder')]):
 img=Image.open(root/base/'Textures/Face.png').convert('RGB');w,h=img.size;x,y=np.meshgrid(np.arange(w)/w,np.arange(h)/h)
 noise=np.random.default_rng(497+i)
 def cloud(k):
  im=Image.fromarray(noise.integers(0,256,(k,k),dtype='uint8')).resize((w,h),Image.Resampling.BICUBIC)
  return np.asarray(im).astype(float)/255.
 def spot(cx,cy,rx,ry):return np.exp(-((x-cx)/rx)**2-((y-cy)/ry)**2)
 out=np.asarray(img).astype(float);skin=np.clip((out[:,:,0]-out[:,:,2]-19)/60,0,1)
 grime=(spot(.28,.53,.105,.18)+spot(.70,.62,.12,.1)+spot(.43,.38,.17,.09))*np.clip(cloud(26)*1.5-.39,0,1)*skin
 out*=1-grime[:,:,None]*np.array([.25,.24,.19]);out+=(cloud(150)-.5)[:,:,None]*4
 for sign in [-1,1]:
  cx=.5+sign*.155
  for j in range(2):
   yy=.558+j*.014+.48*(x-cx)**2+sign*.075*(x-cx)
   crease=np.exp(-((y-yy)/.0024)**2-((x-cx)/.040)**2)*skin
   out-=crease[:,:,None]*np.array([12,13,9])
 cx=[.68,.37,.29][i];cy=[.51,.446,.594][i]
 line=x-cx-(y-cy)*(.30 if i!=1 else -.26)-.002*np.sin(y*123)
 scar=np.exp(-(line/.0029)**2-((y-cy)/.046)**4)
 out+=scar[:,:,None]*np.array([21,12,8])
 chin=(y>.59)*np.clip((130-out[:,:,0])/60,0,1)
 out+=chin[:,:,None]*(cloud(330)**4)[:,:,None]*[12,22,10][i]
 Image.fromarray(out.clip(0,255).astype('uint8')).save(D/('T_Watch_'+variant+'_Face.png'))

