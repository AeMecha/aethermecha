"""Bake the dyed canvas, ripstop inserts, knit bindings and service patch in sRGB."""
from pathlib import Path
import numpy as np
import cv2
from PIL import Image, ImageFont, ImageDraw

out=Path(__file__).resolve().parents[1]/'Source/HandoffCast'
N=1536
rng=np.random.default_rng(4728)
y,x=np.mgrid[0:N,0:N].astype('f')
def noise(scale):
    grid=rng.normal(0,1,(scale,scale)).astype('f')
    return cv2.resize(np.pad(grid,1,mode='wrap'),((scale+2)*N//scale,(scale+2)*N//scale),interpolation=cv2.INTER_CUBIC)[N//scale:N//scale+N,N//scale:N//scale+N]
def save(name,value):Image.fromarray(np.uint8(np.clip(value,0,255))).save(out/(name+'.png'))
slow=noise(8);mottle=noise(48);fuzz=rng.normal(0,1,(N,N)).astype('f')
stain=np.clip(.58*slow+.39*mottle-.15,0,1.4)
for name,col,rough in [('Wax',(44,43,43),164),('Twill',(53,53,55),198),('Binding',(36,36,38),181),('Staff',(37,37,40),212)]:
    warp=.5+.5*np.cos(2*np.pi*(x/8+.12*np.sin(y*2*np.pi/48)))
    weft=.5+.5*np.cos(2*np.pi*y/6)
    twill=np.sin(2*np.pi*(x/12+y/12))
    if name=='Wax': relief=2.5*warp+2.1*weft+1.2*twill
    elif name in ('Twill','Staff'):
        grid=np.minimum(x%64,64-x%64)<2
        relief=2.8*twill+2.1*weft+3.2*(grid|(np.minimum(y%64,64-y%64)<2))
    else:relief=5.1*np.cos(2*np.pi*x/12)+1.3*weft
    worn=4.1*slow+3.1*mottle+1.8*fuzz
    color=np.array(col)+(worn+relief-1.3)[...,None]+stain[...,None]*[5.0,2.7,.3]
    height=relief+.44*fuzz+.8*mottle
    dx=(np.roll(height,-1,1)-np.roll(height,1,1))*.075
    dy=(np.roll(height,-1,0)-np.roll(height,1,0))*.075
    normal=np.stack((-dx,dy,np.ones_like(dx)),-1)
    normal/=np.linalg.norm(normal,axis=2)[...,None]
    save('JayField_'+name,color);save('JayField_'+name+'_N',127.5*(1+normal))
    save('JayField_'+name+'_R',rough-16*stain+6*mottle+2*fuzz+relief)

# A woven service identifier, sized for a person to read across a workbench.
def font(size,bold=False):
    path='/usr/share/fonts/truetype/dejavu/DejaVuSansMono'+('-Bold' if bold else '')+'.ttf'
    return ImageFont.truetype(path,size)
badge=Image.new('RGB',(1024,420),(32,31,30));dr=ImageDraw.Draw(badge)
for rr,c in [(9,(82,72,60)),(16,(38,37,35))]:dr.rounded_rectangle((rr,rr,1023-rr,419-rr),18,outline=c,width=4)
for xx in range(24,996,19):
    for yy in [23,396]:dr.line((xx,yy,xx+9,yy),fill=(92,80,65),width=3)
rust=(205,117,56);bone=(179,169,148)
dr.line([(64,164),(116,90),(185,90),(216,129),(139,227),(64,164)],fill=rust,width=11,joint='curve')
dr.line([(64,164),(216,129),(139,227),(120,141),(116,90)],fill=rust,width=5)
dr.text((250,41),'TECH',font=font(151,True),fill=rust,stroke_width=0)
dr.text((257,225),'REFLUX  /  SERVICE 04',font=font(43,True),fill=bone)
dr.line((62,319,957,319),fill=(112,89,65),width=3)
dr.text((62,330),'THE RUBY    //    FIELD SYSTEMS',font=font(35),fill=(159,151,133))
pix=np.array(badge,float);yy,xx=np.indices(pix.shape[:2]);grain=rng.normal(0,3.4,xx.shape)
pix+=(grain+2*np.cos(xx*np.pi*.5)+1.5*np.sin(yy*2.1))[...,None]
holes=rng.random(xx.shape)<.023;pix[holes]=pix[holes]*.66
save('JayField_ServiceMark',pix)

