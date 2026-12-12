"""Screen-printed Kiln Gate rolling stock instruments and markings, authored at panel resolution."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from math import sin,cos,radians
import numpy as np
out=Path(__file__).resolve().parents[2]/'Source/KilnFoundry'
rng=np.random.default_rng(47);mono='/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
def board(size,tone):
    w,h=size
    return Image.fromarray(np.uint8(np.clip(np.array(tone)+rng.normal(0,2.2,(h,w,1)),0,255)))
def label(x,y,s,size,color,anchor='mm'):
    pen.text((x,y),s,font=ImageFont.truetype(mono,size),anchor=anchor,fill=color,stroke_width=0)
cream=(194,192,159);quiet=(125,149,145);lit=(130,203,187);warn=(221,143,57)
for kind,words,units in [('Traction',('LINE V','TRACTION'),('kV','kA')),('Brake',('BRAKE PIPE','RESERVOIR'),('bar','bar'))]:
    im=board((1024,512),(26,36,35));pen=ImageDraw.Draw(im)
    pen.line((50,70,974,70),fill=(86,105,93),width=3);label(52,38,'KG / '+kind.upper(),30,cream,'lm')
    label(966,39,'04-17',23,quiet,'rm')
    for j,cx in enumerate([268,756]):
        cy=267;pen.ellipse((cx-144,cy-144,cx+144,cy+144),fill=(18,29,28))
        for k in range(37):
            a=radians(143+250*k/36);maj=k%6==0
            if k>=30:col=warn
            elif 11<k<28:col=lit
            else:col=cream
            def p(r):return cx+r*cos(a),cy+r*sin(a)
            pen.line([p(127),p(99 if maj else 114)],fill=col,width=5 if maj else 2)
            if maj:label(*p(83),str(k//6*(2 if kind=='Brake' else 1)),19,cream)
        label(cx,cy+43,units[j],22,quiet);label(cx,459,words[j],29,cream)
    im.save(out/('T_KG_'+kind+'.png'))
im=board((1024,512),(30,34,34));pen=ImageDraw.Draw(im)
label(45,36,'KILN GATE / INTERLOCKS',30,cream,'lm');pen.line((44,73,976,73),fill=quiet,width=3)
for i,word in enumerate(['DOORS','TRACTION','BRAKE','LINE','FANS','AUX BUS']):
    x=55+(i%3)*311;y=102+(i//3)*140
    pen.rounded_rectangle((x,y,x+288,y+111),radius=8,outline=(70,83,79),width=4)
    label(x+142,y+30,word,23,cream)
label(50,454,'RESET',22,quiet,'lm');label(975,454,'AUX / 28 V',22,quiet,'rm')
im.save(out/'T_KG_Interlocks.png')
im=board((1024,256),(31,34,32));pen=ImageDraw.Draw(im)
pen.line((36,26,986,26),fill=quiet,width=5);label(39,114,'04 / KILN',104,cream,'lm');label(984,120,'KG-17',49,warn,'rm');label(42,213,'REFLUX TRANSIT  /  FIELD SERVICE',31,quiet,'lm')
im.save(out/'T_KG_Stamp.png')
