"""Light the actual lunar albedo on a sheared near side. Paint the ejecta by depth."""
from geography import ROOT
import numpy as np,cv2
from PIL import Image
rng=np.random.default_rng(42061)
w=2048;yy,xx=np.indices((w,w),dtype='f')
cx,cy,r=930,907,478
x=(xx-cx)/r;y=(cy-yy)/r
z=np.sqrt(np.maximum(0,1-x*x-y*y))
src=np.asarray(Image.open(ROOT/'Source/lroc_color_poles_4k.tif').convert('RGB'))
u=((np.arctan2(x,z)+.22)/(2*np.pi)+.5)*(src.shape[1]-1);v=(.5-np.arcsin(np.clip(y,-1,1))/np.pi)*(src.shape[0]-1)
al=cv2.remap(src,u.astype('f'),v.astype('f'),cv2.INTER_LINEAR).astype('f')/255.
fissure=-.41+.18*x+.065*np.sin(12*x)+.041*np.sin(32*x+.4)+.018*np.sin(89*x)+.006*np.sin(175*x)
lit=np.clip(.64*x+.46*y+.56*z,0,1)
face=((x*x+y*y<1)&(y>fissure))
rgb=np.zeros((w,w,4),'uint8')
# Tiny jagged clasts, with a cool shadow face and a directional highlight.
def rock(X,Y,rad,light,alpha):
 skew=rng.uniform(.42,.85);tilt=rng.uniform(-.8,.8);angles=np.arange(7)*2*np.pi/7+rng.uniform(0,.5);length=rad*rng.uniform(.55,1.3,7)
 dx=length*np.cos(angles);dy=skew*length*np.sin(angles)
 pts=np.int32(np.column_stack((X+dx*np.cos(tilt)-dy*np.sin(tilt),Y+dx*np.sin(tilt)+dy*np.cos(tilt))))
 mid=np.array([X+rad*.14,Y-rad*.18],dtype='i')
 for k in range(7):
  side=np.clip(light*(.65+.34*np.sin(angles[k]+.8)+rng.uniform(-.10,.10)),5,241)
  c=(int(side*.86),int(side*.91),int(side),int(alpha));cv2.fillConvexPoly(rgb,np.array([pts[k],pts[(k+1)%7],mid]),c,lineType=cv2.LINE_AA)
clasts=[]
for _ in range(6800):
 a=rng.uniform(-np.pi,np.pi);rad=np.clip(rng.normal(1.15,.27),.50,2.03);X=rad*np.cos(a);Y=.18*rad*np.sin(a)-.48-.21*X
 Y+=rng.normal(0,.045+.065*abs(X));X+=rng.normal(0,.045)
 size=min(14,.8+rng.pareto(2.5)*2.6)
 clasts.append((np.sin(a)>0,cx+X*r,cy-Y*r,size,rng.uniform(65,208),rng.uniform(100,250)))
for front,*data in clasts:
 if not front:rock(*data)
surface=np.clip((al-.50)*1.55+.55,.11,1.)*(.14+.91*lit[:,:,None]**.84)*np.array([.94,.96,1.])
edge=np.exp(-np.maximum(0,y-fissure)*69)*(.22+.78*lit)
surface+=edge[:,:,None]*np.array([.12,.13,.15])
rgb[face,:3]=np.uint8(np.clip(surface[face],0,1)*255);rgb[face,3]=255
for front,X,Y,size,light,alpha in clasts:
 if front and (Y>cy+r*(.34+.17*(X-cx)/r) or (X-cx)**2+(Y-cy)**2>r*r):rock(X,Y,size,light,alpha)
for _ in range(105):
 X=rng.normal(.1,.56);Y=-.56-.16*X+rng.normal(0,.13);rock(cx+X*r,cy-Y*r,rng.uniform(3,20),rng.uniform(47,167),255)
Image.fromarray(rgb).save(ROOT/'Source/T_Moonfall.png')
