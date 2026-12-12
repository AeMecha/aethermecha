"""Compare the supplied wordmark and final coverage on the two native renders."""
from pathlib import Path
import json
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates
root=Path(__file__).resolve().parents[1]
movie=Path('/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/NeonWard')
wm=np.array(Image.open(root/'Source/T_TitleAetherMecha.png').convert('L'))/255.
yy,xx=np.mgrid[:804,:1920]
v=((yy+.5)/804-.5)/.894+457./941.
wide=((xx+.5)/1920-.5)*1672./.665+839.5+140.
source=wide.copy()
for i,mid in enumerate([293,392,517.5,645.5,757,870.5,1033.5,1138.5,1268,1387.5]):
 source-=28.*(wide>=mid+28*i+14)
u=source/1672.
expected=map_coordinates(wm,[v*wm.shape[0]-.5,u*wm.shape[1]-.5],order=1,mode='constant',cval=0.)
glyph=expected>.84
def rgb(folder,frame):return np.asarray(Image.open(movie/folder/f'{frame:06d}.jpeg'),dtype=np.float32)
values=[];images=[]
for f in [1440,1464,1488,1512,1536,1560,1620,1680,1776]:
 a=rgb('FramesReview',f);b=rgb('FramesCleanTail',f)
 difference=np.max(np.abs(a-b),axis=2);values.append(round(float(np.mean(difference[glyph])),2))
 if f in [1620,1680,1776]:images.append(a)
 if f==1680:
  measured=difference>44;measured[(yy<330)|(yy>470)]=False
  score=(measured & (expected>.25)).sum()/(measured | (expected>.25)).sum()
yx=np.argwhere(expected>.25);midpoint=(yx.min(axis=0)+yx.max(axis=0))/2
assert np.max(np.abs(midpoint-[401.5,959.5]))<1.2,midpoint
assert min(np.diff(values[:6]))>1 and values[0]<8 and score>.84,(values,score)
fixed=max(float(np.mean(np.abs(images[0][glyph]-im[glyph]))) for im in images[1:])
interior=images[0][310:735,55:1830];motion=float(np.mean(np.abs(interior-images[-1][310:735,55:1830])))
assert fixed<5 and motion>1,(fixed,motion)
report=dict(source='TitleAetherMecha.png',center_xy_px=[float(midpoint[1]),float(midpoint[0])],added_tracking_source_px=28,native_glyph_mask_overlap=round(float(score),3),fade_samples=values,locked_glyph_average_pixel_change=round(fixed,3),city_average_pixel_change=round(motion,3))
(root/'Source/title_verification.json').write_text(json.dumps(report,indent=2));print(report)

