from pathlib import Path
from PIL import Image,ImageFont,ImageDraw
import numpy as np
S=Path(__file__).resolve().parents[1]/'Source';rng=np.random.default_rng(149)
def font(z,bold=False):
 return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if bold else '')+'.ttf',z)
for name,title,left,right,ink in [('KilnGate','KILN GATE','REFLUX   /   LOWER TRANSIT','LOCAL    04', (255,209,129)),('Bellows','THE BELLOWS','MUNICIPAL HEAT EXCHANGE','RX-F     16',(244,122,68)),('OuterRing','OUTER RING','ABYSSAL TRANSIT AUTHORITY','LINE    09',(129,226,223))]:
 W,H=1024,256;im=Image.new('RGB',(W,H),(16,27,31));d=ImageDraw.Draw(im)
 d.rectangle((10,10,W-11,H-11),outline=(68,85,86),width=3)
 d.rectangle((27,34,41,H-29),fill=ink);d.text((60,28),left,font=font(25,True),fill=ink)
 d.line((60,73,957,73),fill=ink,width=2)
 d.text((54,79),title,font=font(88,True),fill=ink,stroke_width=0)
 d.text((61,201),'M  /  07     •     UNDERCITY SERVICES',font=font(17,True),fill=(159,176,170));d.text((754,199),right,font=font(21,True),fill=ink)
 for x in (20,1003):
  for y in (19,236):d.ellipse((x-3,y-3,x+3,y+3),fill=(119,121,110))
 arr=np.array(im).astype(float);arr[::4]*=.87;arr+=rng.normal(0,3,(H,W,1))
 Image.fromarray(np.uint8(np.clip(arr,0,255))).save(S/('T_'+name+'.png'))

