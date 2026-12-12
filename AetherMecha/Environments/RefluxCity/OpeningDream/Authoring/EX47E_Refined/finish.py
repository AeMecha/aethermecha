"""Fine directional scuffing, flaked primer and oxide under a brushed surface."""
from pathlib import Path
import math,random
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
rng=random.Random(477);N=2048;out=Path(__file__).resolve().parents[2]/'Source/EX47E_Refined'
chip=Image.new('L',(N,N));scuff=Image.new('L',(N,N));dirt=Image.new('L',(N,N))
c,s,d=map(ImageDraw.Draw,(chip,scuff,dirt))
def line(draw,x,y,shape,value,width):
 for dx in (-N,0,N):
  for dy in (-N,0,N):draw.line([(x+dx+xx,y+dy+yy) for xx,yy in shape],value,width=width)
for j in range(710):
 x,y=rng.randrange(N),rng.randrange(N);th=rng.gauss(-.54,.37) if j%4 else rng.uniform(-math.pi,math.pi)
 length=rng.uniform(4,32) if j%32 else rng.uniform(54,135)
 shape=[(0,0),(.29*length*math.cos(th+.037),.29*length*math.sin(th+.037)),(length*math.cos(th),length*math.sin(th))]
 line(s,x,y,shape,rng.randrange(56,198),1 if j%7 else 2)
 if j%8==0:line(c,x+1,y+1,[(a*.23,b*.23) for a,b in shape],rng.randrange(56,173),rng.choice([1,2,2,3]))
for j in range(160):
 x,y=rng.randrange(N),rng.randrange(N);a=rng.uniform(1,5.5);b=a*rng.uniform(.26,.66)
 points=[(a*math.cos(t*.785)*rng.uniform(.66,1.27),b*math.sin(t*.785)*rng.uniform(.77,1.22)) for t in range(8)]
 c.polygon([(x+i,y+k) for i,k in points],fill=rng.randrange(80,178))
for j in range(250):
 x,y=rng.randrange(N),rng.randrange(N);wid=rng.randrange(3,15);length=rng.randrange(18,95)
 d.ellipse((x-wid,y,x+wid,y+length),rng.randrange(15,99))
dirt=dirt.filter(ImageFilter.GaussianBlur(10))
noise=np.asarray(Image.fromarray(np.random.default_rng(997).integers(9,114,(64,64),dtype=np.uint8)).resize((N,N),Image.Resampling.BICUBIC),dtype=np.float32)
soil=Image.fromarray(np.clip(np.asarray(dirt,float)*.65+noise,0,255).astype('uint8'))
Image.merge('RGB',(chip,scuff,soil)).save(out/'T_EX47E_Wear.png')
r=np.random.default_rng(558);grain=r.normal(0,.15,(N,N)).astype(np.float32)
brushed=np.array(Image.fromarray(r.normal(100,20,(N,80)).clip(0,255).astype('uint8')).resize((N,N),Image.Resampling.BILINEAR),dtype=np.float32)/255.
H=(.32*brushed+grain*.21-np.asarray(chip,float)/255*.65-np.asarray(scuff,float)/255*.39)
gx=(np.roll(H,1,1)-np.roll(H,-1,1))*.45;gy=(np.roll(H,1,0)-np.roll(H,-1,0))*.45
z=np.ones_like(gx);norm=np.sqrt(gx*gx+gy*gy+z*z)
Image.fromarray(np.clip((np.dstack((gx/norm,gy/norm,z/norm))*.5+.5)*255,0,255).astype('uint8')).save(out/'T_EX47E_SurfaceNormal.png')
