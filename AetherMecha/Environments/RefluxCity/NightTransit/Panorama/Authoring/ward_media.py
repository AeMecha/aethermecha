"""Print layer for the Vesper reclamation exchange's public air-quality display."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
p=Path(__file__).resolve().parents[1]
im=Image.new('RGBA',(768,1248),(0,0,0,0))
d=ImageDraw.Draw(im)
def face(size,bold=False):
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if bold else '')+'.ttf',size)
d.rectangle((0,0,767,185),fill=(5,32,44,251))
d.text((42,12),'V E S P E R',font=face(98,True),fill=(201,249,242))
d.text((48,130),'MUNICIPAL AIR EXCHANGE     /     04',font=face(25),fill=(103,206,205))
d.rectangle((0,930,767,1248),fill=(3,25,36,248))
for i,r in enumerate((38,66,91)):
    d.arc((58-r*.49,988-r*.28,58+r,988+r),215,342,fill=(101,225,222),width=5)
d.text((52,1010),'BREATHE',font=face(97,True),fill=(211,255,245))
d.text((55,1114),'BELOW THE STONE',font=face(41),fill=(135,218,217))
d.line((55,1193,710,1193),fill=(103,189,184),width=2)
im.save(p/'Source/T_VesperPrint.png')
im=Image.new('RGB',(1100,650),(15,9,12))
d=ImageDraw.Draw(im)
d.rounded_rectangle((18,18,1080,630),24,outline=(141,34,33),width=8)
d.text((54,32),'KILN  /  NETWORK',font=face(46,True),fill=(255,108,71))
d.text((56,117),'PRESSURE',font=face(85,True),fill=(243,58,51))
d.text((57,206),'EXCHANGE',font=face(85,True),fill=(247,68,60))
d.line([(54,355),(395,355),(475,422),(636,422),(720,341),(1020,341)],fill=(242,58,45),width=13)
for i in (54,173,290,395,585,820,1005):
    y=355 if i<=395 else 422 if i==585 else 341
    d.ellipse((i-10,y-10,i+10,y+10),fill=(255,170,110))
d.text((57,486),'SECTORS    06  /  07  /  08',font=face(45),fill=(237,119,78))
for i in range(55):d.rectangle((56+i*18,575,62+i*18,590),fill=(114,42,35) if i%5 else (247,85,56))
im.save(p/'Source/T_KilnPressure.png')
