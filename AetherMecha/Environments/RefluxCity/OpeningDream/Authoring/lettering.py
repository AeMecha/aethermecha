from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np
S=Path(__file__).resolve().parents[1]/'Source'
fontfile='/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf'
W,H=2048,384
im=Image.new('L',(W,H));d=ImageDraw.Draw(im);font=ImageFont.truetype(fontfile,246)
chars='AetherMecha'; advances=[font.getlength(c) for c in chars];space=20;x=(W-sum(advances)-space*(len(chars)-1))/2
for ch,advance in zip(chars,advances):
 d.text((x,264),ch,font=font,anchor='ls',fill=255,stroke_width=0);x+=advance+space
rgba=Image.new('RGBA',(W,H),'white');rgba.putalpha(im);rgba.save(S/'T_AetherMecha_Title.png')

