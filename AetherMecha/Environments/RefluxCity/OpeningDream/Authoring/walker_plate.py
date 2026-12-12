"""Unit identification plate for the lantern tenements maintenance loader."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import random
dst=Path(__file__).resolve().parents[1]/'Source/Walker/T_LanternTag.png'
im=Image.new('RGB',(1024,192),(33,39,40));draw=ImageDraw.Draw(im)
font='/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf'
draw.rounded_rectangle((5,5,1018,185),radius=11,outline=(139,127,94),width=5)
draw.text((88,4),'LT–07',font=ImageFont.truetype(font,114),fill=(218,190,123),stroke_width=1)
draw.line((486,35,486,155),fill=(106,100,83),width=3)
draw.text((518,23),'LANTERN WORKS',font=ImageFont.truetype(font,42),fill=(192,188,164))
draw.text((520,89),'SERVICE  /  7.2 t',font=ImageFont.truetype(font,32),fill=(175,153,107))
for x in [36,987]:
 for y in [33,157]:draw.ellipse((x-7,y-7,x+7,y+7),fill=(101,103,95));draw.line((x-4,y+2,x+4,y-2),fill=(38,39,37),width=2)
rng=random.Random(47)
for i in range(1200):
 x,y=rng.randrange(1024),rng.randrange(192);draw.line((x,y,x+rng.randrange(1,7),y+1),fill=(65,63,53))
im.save(dst)
