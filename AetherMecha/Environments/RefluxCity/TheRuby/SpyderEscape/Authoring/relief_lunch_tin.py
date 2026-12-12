"""A worker's pressed-steel lunch carrier. Coordinates are metres about its balance point."""
from pathlib import Path
from math import sin,cos,pi,exp
import sys
contact_version="--contact-rim" in sys.argv
a=Path(__file__).resolve().parent;lib=a.parents[1]/'SpyderTunnel/Authoring/bore.py'
env={'__file__':str(lib)};exec(lib.read_text().split('b=Mesh()')[0],env);env['src']=a.parent/'Source/Relief'
m=env['Mesh']()
def ring(z,r):
 pts=[]
 for i in range(96):
  ang=2*pi*i/96;wrapped=(ang-.61+pi)%(2*pi)-pi
  dent=.020*exp(-(wrapped/.39)**2-((z-.012)/.035)**2)
  foot=exp(-(wrapped/.46)**2-((z+.063)/.027)**2) if contact_version else 0.
  rr=r-dent-.012*foot+.0008*cos(ang*5)*cos(22*z)
  pts.append((rr*cos(ang),rr*sin(ang),z+.0065*foot))
 return pts
last=None
for z,r,mat in [(-.071,.100,'Alloy'),(-.069,.113,'Alloy'),(-.062,.123,'Alloy'),(-.054,.122,'Graphite'),(-.050,.120,'Alloy'),(-.032,.121,'Enamel'),(-.026,.121,'Enamel'),(-.022,.121,'Alloy'),(.004,.122,'Enamel'),(.052,.124,'Enamel'),(.054,.124,'Graphite'),(.056,.129,'Alloy'),(.064,.130,'Alloy'),(.068,.124,'Alloy'),(.073,.117,'Enamel'),(.077,.102,'Enamel'),(.078,.033,'Enamel')]:
 row=ring(z,r)
 if last is None:m.poly(row[::-1],'Graphite')
 else:
  for j in range(len(row)):
   k=(j+1)%len(row);m.poly([last[j],last[k],row[k],row[j]],mat,smooth=True)
 last=row
m.poly(last,'Enamel')
for sg in [-1,1]:
 m.box((sg*.117,0,.055),(.019,.031,.033),'Graphite')
m.tube([(-.122,0,.058),(-.124,0,.096),(-.113,0,.140),(-.079,0,.160),(-.038,0,.164),(.038,0,.164),(.080,0,.158),(.114,0,.138),(.124,0,.095),(.122,0,.058)],.0048,'Alloy',14)
m.tube([(-.043,0,.164),(.043,0,.164)],.009,'Graphite',16)
m.box((0,-.122,.041),(.031,.011,.050),'Alloy');m.box((0,-.130,.042),(.018,.008,.025),'Graphite')
for sg in [-1,1]:
 m.box((sg*.045,-.115,.017),(.013,.008,.037),'Label')
for j in range(5):
 a0=-1.3+j*.06
 m.tube([(.122*cos(a0),.122*sin(a0),-.012+j*.001),(.123*cos(a0+.09),.123*sin(a0+.09),-.001+j*.002)],.0009,'Alloy',5)
m.save('SM_Shift_DentedRim' if contact_version else 'SM_Shift_LunchTin')

