"""Tileable packed surface data and the original stamped identification plate."""
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import gaussian_filter
D=Path(__file__).resolve().parents[1]/'Source/Relief';n=1024;rng=np.random.default_rng(4709)
x=rng.normal(size=(n,n));fine=gaussian_filter(x,(.58,13),mode='wrap');grain=gaussian_filter(x,10,mode='wrap');grain/=grain.std()
mask=Image.new('L',(n,n));pen=ImageDraw.Draw(mask)
for j in range(580):
 x0,y0=rng.uniform(0,n,2);dx=rng.uniform(7,120)*rng.choice([-1,1]);dy=rng.normal(-1,5);ink=int(rng.uniform(35,218))
 for a in (-n,0,n):
  for b in (-n,0,n):pen.line([(x0+a,y0+b),(x0+dx*.47+a,y0+dy*.44+b),(x0+dx+a,y0+dy+b)],fill=ink,width=1+(j%23==0))
scuff=np.asarray(mask)/255;v=np.clip(.53+fine*.65+grain*.032+scuff*.32,0,1);rough=np.clip(.38+fine*.42+grain*.045-scuff*.19,.16,.68)
img=np.uint8(255*np.stack([v,rough,scuff],axis=2));Image.fromarray(img).save(D/'T_Arc_MillFinish.png')
plate=Image.new('RGB',(768,256),(30,35,36));d=ImageDraw.Draw(plate)
def font(s):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',s)
d.rectangle((8,8,759,247),outline=(134,141,136),width=4);d.rectangle((26,35,46,211),fill=(210,114,39));d.text((69,26),'LOCK 09   /   P–47',font=font(45),fill=(195,199,187));d.text((67,89),'PLASMA',font=font(91),fill=(210,215,202))
for j in range(27):d.line((560+j*6,45,560+j*6,85 if j%5 else 106),fill=(158,166,157),width=2)
plate.save(D/'T_Arc_FoundryPlate.png')

