from pathlib import Path
import math,random
import numpy as np
from PIL import Image,ImageFont,ImageDraw,ImageFilter
d=Path(__file__).resolve().parents[2]/'Source/EX47E'
f='/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
def font(s):return ImageFont.truetype(f,s)
sign=Image.new('RGB',(512,140),(172,164,143));p=ImageDraw.Draw(sign)
p.rounded_rectangle((4,5,507,134),radius=8,outline=(57,54,45),width=4)
p.text((22,11),'EX-47E',font=font(58),fill=(42,43,39));p.text((24,81),'FIELD SYSTEMS / REFLUX',font=font(23),fill=(59,57,45))
for j in range(6):p.rectangle((380+j*15,25,386+j*15,72),fill=(70,64,48))
sign.save(d/'T_EX47E_Badge.png')
im=Image.new('RGB',(384,320),(171,159,130));p=ImageDraw.Draw(im)
p.polygon([(192,12),(14,297),(370,297)],fill=(52,48,38));p.polygon([(192,34),(35,285),(348,285)],fill=(221,147,28))
for a in [-90,30,150]:p.pieslice((116,116,268,268),a-27,a+27,fill=(36,34,29))
p.ellipse((163,163,221,221),fill=(221,147,28));p.ellipse((175,175,209,209),fill=(36,34,29))
im.save(d/'T_EX47E_Warning.png')
im=Image.new('RGB',(1024,640),(15,12,10));p=ImageDraw.Draw(im);ink=(254,156,57)
p.text((45,36),'EX-47E  /  THERMAL CONTROL',font=font(45),fill=ink);p.line((46,110,970,110),fill=(204,111,36),width=4)
for i,(a,b) in enumerate([('POWER SYSTEM','ONLINE'),('BATTERY CHARGE','94%'),('THERMAL LOAD','37%'),('HEAT REJECTION','NOMINAL'),('THERMAL RESERVE','63%')]):
 p.text((48,149+i*87),a,font=font(38),fill=ink);p.text((727,149+i*87),b,font=font(38),fill=ink)
im.save(d/'T_EX47E_Readout.png')
rng=random.Random(47017);N=1024
chip=Image.new('L',(N,N));scr=Image.new('L',(N,N));a=ImageDraw.Draw(chip);b=ImageDraw.Draw(scr)
for i in range(1340):
 x,y=rng.randrange(N),rng.randrange(N);r=rng.uniform(.7,4.3) if i%11 else rng.uniform(3,8);aspect=rng.uniform(.30,1.15)
 pts=[(x+math.cos(j*math.tau/9)*r*rng.uniform(.55,1.2),y+math.sin(j*math.tau/9)*r*aspect*rng.uniform(.6,1.3)) for j in range(9)]
 for dx in (-N,0,N):
  for dy in (-N,0,N):a.polygon([(i+dx,j+dy) for i,j in pts],fill=rng.randrange(155,255) if dx==dy==0 else 182)
for k in range(340):
 x,y=rng.randrange(N),rng.randrange(N);th=rng.gauss(-.73,.43);l=rng.uniform(5,76);v=rng.randrange(72,228)
 for dx in (-N,0,N):
  for dy in (-N,0,N):b.line((x+dx,y+dy,x+dx+l*.49*math.cos(th),y+dy+l*.49*math.sin(th),x+dx+l*math.cos(th+.025),y+dy+l*math.sin(th+.025)),fill=v,width=1+(k%13==0))
Image.merge('RGB',(chip,scr,chip.filter(ImageFilter.GaussianBlur(2.2)))).save(d/'T_EX47E_Wear.png')
