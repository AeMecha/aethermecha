"""Two authored states for each physical display, using the opening's transit graphic language."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import math
out=Path(__file__).resolve().parents[1]/'Source'
def font(size,mono=False):
 name='DejaVuSansMono-Bold.ttf' if mono else 'DejaVuSans-Bold.ttf'
 return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/'+name,size)
def panel(kind,alt):
 im=Image.new('RGB',(768,384),(10,20,26) if kind=='Line' else (25,16,16));g=ImageDraw.Draw(im)
 pale=(196,231,217) if kind=='Line' else (251,201,143);c=(65,197,188) if kind=='Line' else (236,118,70)
 def label(x,y,txt,sz,ink=pale):g.text((x,y),txt,font=font(sz),fill=ink,stroke_width=0)
 label(24,12,'REFLUX   /   LOWER TRANSIT' if kind=='Line' else 'THE BELLOWS   /   MUNICIPAL HEAT',25)
 g.line((24,58,744,58),fill=c,width=4)
 if kind=='Line':
  label(18,45,'09' if alt else '04',168)
  label(278,84,'OUTER' if alt else 'KILN',68);label(278,169,'RING' if alt else 'GATE',68,c)
  pts=[(40,300),(261,300),(320,261),(475,261),(531,300),(718,300)]
  g.line(pts,fill=c,width=10,joint='curve')
  for i,(xx,yy) in enumerate(pts):
   rr=14 if i==(4 if alt else 1) else 8
   g.ellipse((xx-rr,yy-rr,xx+rr,yy+rr),fill=(17,34,39),outline=pale,width=5)
  label(25,327,'TRANSFER OPEN' if alt else 'LOCAL ARRIVING',29)
  g.polygon([(674,334),(711,334),(711,323),(741,344),(711,366),(711,354),(674,354)],fill=c)
 else:
  center=(166,207)
  for rr,w,col in [(109,9,c),(83,3,pale)]:g.arc((166-rr,207-rr,166+rr,207+rr),132,411,fill=col,width=w)
  for k in range(12):
   t=math.radians(136+24*k);pts=[(166+q*math.cos(t),207+q*math.sin(t)) for q in [94,105]];g.line(pts,fill=pale,width=4)
  t=math.radians(313 if alt else 282);g.line([center,(166+86*math.cos(t),207+86*math.sin(t))],fill=pale,width=8)
  g.ellipse((155,196,177,218),fill=c);label(303,83,'HEAT',63);label(296,148,'76' if alt else '72',126,c);label(519,223,'BAR',38)
  label(29,327,'EXCHANGER  07',28)
  for i in range(12):g.rectangle((465+i*22,335,479+i*22,359),fill=c if i<(10 if alt else 8) else (61,51,46))
 return im
for kind in ('Line','Heat'):
 atlas=Image.new('RGB',(1536,384))
 for i in range(2):atlas.paste(panel(kind,bool(i)),(i*768,0))
 atlas.save(out/('T_Neon_'+kind+'.png'))

