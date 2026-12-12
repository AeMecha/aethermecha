"""Bake two half-second-plus volumes for the exchange. R is optical density, G is
incandescence and B is the light transmitted from the roof. Z slices tile 8 by 8."""
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter,map_coordinates
from PIL import Image
out=Path(__file__).resolve().parents[1]/'Source/Relief';rng=np.random.default_rng(894)
nz,ny,nx=64,128,128
z,y,x=np.meshgrid(np.linspace(-70,560,nz,dtype=np.float32),np.linspace(665,2095,ny,dtype=np.float32),np.linspace(-1010,1290,nx,dtype=np.float32),indexing='ij')
core=np.array([486,1640,242])
def field(sigma):
 n=gaussian_filter(rng.standard_normal((54,54,54),dtype=np.float32),sigma=sigma,mode='wrap');return n/max(.01,n.std())
n0,n1,n2=[field(s) for s in (1.8,1.3,1.1)]
def noise(a,u,v,w):return map_coordinates(a,(u,v,w),order=1,mode='grid-wrap',prefilter=False)
def s(a,b,x):
 k=np.clip((x-a)/(b-a),0,1);return k*k*(3-2*k)
lobes=[(0,0,0,275,260,205,0,1.0),(-99,-41,83,205,249,148,1,.93),(94,35,51,182,199,168,2,.87),(-198,36,118,205,211,139,3,.74),(89,-145,77,204,205,132,3,.72),(-125,-195,71,206,226,129,4,.85),(219,71,97,186,208,153,4,.57),(-272,-83,3,199,210,94,4,.63),(-62,-220,-76,188,206,115,3,.85)]
# One low, turbulent bank moves down each side aisle. Its top rolls over the slower core.
for j in range(11):
 ang=j*2.40+.31;reach=220+j*51;dx=np.sin(ang)*(250+j*50);dy=-reach*(.7+.29*np.cos(ang));lobes.append((dx,dy,-135+21*np.sin(ang),188+j*7,211+j*7,85+j*8,5+j*.7,.23+.34*(j%3==1)))
for j in range(5):lobes.append((-150-120*j,-418-111*j,-148+j*7,255+29*j,247+18*j,115+9*j,10+j*.87,.15))
for half in range(2):
 atlas=np.zeros((4096,4096,3),dtype=np.uint8)
 for k in range(16):
  f=(16*half+k)*1.16;t=f/24
  curl=noise(n0,x*.0121+8,y*.0121+9,z*.0145-2.35*t)
  turbulent=noise(n1,x*.028+curl*.87,y*.028+.55*np.sin(z*.011-t*2),z*.028-4.15*t)
  fine=noise(n2,x*.079+t*.69+curl*.45,y*.079+turbulent*.48,z*.079-5.8*t)
  # Continuous warped coordinates fold all adjacent lobes into the same gas.
  wx=x+22*curl+11*turbulent;wy=y+17*turbulent+15*np.sin(z*.014+curl-t*2);wz=z+16*curl+11*turbulent
  density=np.zeros_like(x);temp=np.zeros_like(x)
  for dx,dy,dz,ex,ey,ez,birth,glow in lobes:
   age=max(0,(f-birth)/24)
   if age<=0:continue
   travel=1-np.exp(-age*4.0);grow=.06+.96*(1-np.exp(-age*3.45))
   cx=core[0]+dx*travel;cy=core[1]+dy*travel;cz=core[2]+dz*travel+(.47*ez*age if glow>.5 else 13*age)
   rad=np.sqrt(((wx-cx)/(ex*grow))**2+((wy-cy)/(ey*grow))**2+((wz-cz)/(ez*grow))**2)
   shape=1-rad+(.095*curl+.076*turbulent+.032*fine)*min(1,age*6)
   amount=s(-.20,.18,shape)*(.75+.24*s(-1.1,1.3,turbulent));density=np.maximum(density,amount)
   # Sheets of flame roll around a cooler pocket. Soot accumulates first on the skin.
   heat=np.exp(-age*(1.92 if glow>.5 else 3.7))*glow*s(-.13,.13,shape)*(.72+.21*turbulent+.11*fine+.08*curl)
   heat+=.14*glow*np.exp(-((shape-.26)/.17)**2)*s(-1,1,turbulent)
   temp=np.maximum(temp,heat)
  roof=1-s(504,557,z);floor=s(-9,10,z)
  density*=roof*floor;temp*=roof*floor
  # Integrate an overhead extinction term rather than lighting the entire smoke orange.
  over=np.zeros_like(density)
  for dz,dx,dy,weight in [(1,0,0,.35),(3,-1,1,.36),(6,-2,1,.38),(10,-3,2,.30)]:
   shifted=np.roll(density,(-dz,dy,dx),axis=(0,1,2));shifted[-dz:]=0;over+=shifted*weight
  light=np.exp(-over*2.7)
  rgb=np.stack((density,np.clip(temp,0,1),light),axis=-1)
  by,bx=divmod(k,4)
  for iz in range(nz):
   zy,zx=divmod(iz,8);oy=by*1024+zy*128;ox=bx*1024+zx*128
   atlas[oy:oy+128,ox:ox+128]=np.rint(rgb[iz]*255).astype('uint8')
 Image.fromarray(atlas).save(out/f'T_LockNine_Pressure{half}.png',compress_level=4)
 print('VOLUME BANK',half,flush=True)
