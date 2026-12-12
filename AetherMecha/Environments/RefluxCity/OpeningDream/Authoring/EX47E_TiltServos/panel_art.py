"""Screen-printed switch legends and dial scales for the paired overhead panels."""
from math import sin,cos,radians
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np
out=Path(__file__).resolve().parents[2]/'Source/EX47E_TiltServos'
font='/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
W,H=1200,560
def ink(text,x,y,size,color):
    pen.text((x,y),text,font=ImageFont.truetype(font,size),fill=color,anchor='mm',stroke_width=0)
paper=(189,182,149);amber=(223,153,64);quiet=(126,133,124)
for bank in ('Switches','Gauges'):
    rng=np.random.default_rng(470)
    grain=rng.normal(0,2.4,(H,W,1))+rng.normal(0,.7,(H,1,1))
    img=Image.fromarray(np.clip(np.array([34,39,39])+grain,0,255).astype('uint8'))
    pen=ImageDraw.Draw(img)
    pen.rounded_rectangle((17,14,W-18,H-16),radius=22,outline=(87,91,84),width=2)
    if bank=='Switches':
        ink('AUXILIARY BUS',373,73,40,paper)
        ink('DC / 28 V',965,73,27,quiet)
        pen.line((78,123,1122,123),fill=(125,124,103),width=3)
        for x,code,lamp in [(256,'PUMP','FLOW'),(600,'FANS','EXTR'),(944,'BUS TIE','LINK')]:
            ink(lamp,x,193,24,quiet)
            ink(code,x,478,34,paper)
        for x in (425,776):pen.line((x,157,x,484),fill=(77,82,76),width=3)
    else:
        ink('HYD / THERMAL',600,65,34,paper)
        for cx,title,unit in [(348,'PRESS','BAR'),(852,'COOLANT','°C')]:
            cy=300;r=148
            pen.ellipse((cx-r,cy-r,cx+r,cy+r),fill=(19,26,25))
            for k in range(29):
                a=radians(150+k*240/28);major=k%4==0
                col=(231,127,53) if k>24 else paper
                pen.line((cx+114*cos(a),cy+114*sin(a),cx+(94 if major else 104)*cos(a),cy+(94 if major else 104)*sin(a)),fill=col,width=4 if major else 2)
                if major:
                    ink(str(round(k*(10 if title=='PRESS' else 4))),cx+78*cos(a),cy+78*sin(a),19,paper)
            ink(unit,cx,cy+44,20,quiet)
            ink(title,cx,490,30,paper)
    img.save(out/('T_EX47E_OH_'+bank+'.png'))
