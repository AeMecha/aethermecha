"""A fictional foundry plasma forearm with a recessed glazed throat, worn segmented shroud and screened charge channels."""
from pathlib import Path
from math import sin,cos,pi
A=Path(__file__).resolve().parent;D=A.parent/'Source/Relief';base=A.parents[1]/'SpyderTunnel/Authoring/bore.py';env={'__file__':str(base)};exec(base.read_text().split('b=Mesh()')[0],env);env['src']=D;Mesh=env['Mesh']
m=Mesh()
def point(a,y,r):return (r*cos(a),y,r*sin(a))
def arc(profile,mat,lo=0,hi=2*pi,segs=64,smooth=True):
 for j,((y,r),(yy,rr)) in enumerate(zip(profile,profile[1:])):
  for i in range(segs):
   aa=lo+(hi-lo)*i/segs;ab=lo+(hi-lo)*(i+1)/segs
   v0,v1=(r/.096,rr/.096) if mat=='Lens' else (y,yy)
   m.poly([point(aa,y,r),point(ab,y,r),point(ab,yy,rr),point(aa,yy,rr)][::-1],mat,[(i/segs,v0),(i/segs+1/segs,v0),(i/segs+1/segs,v1),(i/segs,v1)][::-1],smooth)
def ring(y0,y1,ra,rb,mat):
 arc([(y0,ra),(y0+.009,rb),(y1-.009,rb),(y1,ra),(y1,ra-.008),(y0,ra-.008)],mat)
m.tube([(-.34,0,0),(.34,0,0)],.215,'Graphite',40)
for s in (-1,1):
 m.tube([(s*.321,0,0),(s*.351,0,0)],.14,'Alloy',48);m.tube([(s*.350,0,0),(s*.359,0,0)],.084,'Carbon',32)
arc([(-.24,.073),(-.20,.228),(-.135,.277),(.18,.292),(.38,.251),(.65,.218),(.80,.198),(1.48,.156),(1.67,.141)],'Carbon')
for k in range(6):
 theta=k*2*pi/6;span=.45
 profile=[(-.16,.25),(-.12,.288),(.045,.311),(.31,.284),(.54,.25),(.61,.213)]
 arc(profile,'Graphite',theta-span,theta+span,11)
 for ang in [theta-span,theta+span]:
  for (y,r),(yy,rr) in zip(profile,profile[1:]):m.poly([point(ang,y,r-.021),point(ang,y,r),point(ang,yy,rr),point(ang,yy,rr-.021)],'Alloy')
 for off in (-.30,.30):
  loc=point(theta+off,.19,.298);x,y,z=loc;m.tube([(x*.995,y,z*.995),(x*1.015,y,z*1.015)],.013,'Alloy',8)
ring(.58,.66,.209,.232,'Alloy');ring(.69,.74,.201,.214,'Copper')
for k in range(8):
 theta=k*pi/4;span=.208
 arc([(.68,.205),(.73,.229),(1.26,.205),(1.45,.182),(1.50,.159)],'Alloy' if k%3 else 'Graphite',theta-span,theta+span,6)
 for j in range(10):
  y=.76+.058*j;r=.204-(y-.76)*.040
  arc([(y,r),(y+.019,r+.006),(y+.029,r)],'Copper',theta+.225,theta+.541,5)
 arc([(.747,.203),(1.38,.178)],'Charge',theta+.353,theta+.403,4)
ring(1.38,1.43,.177,.201,'Carbon');ring(1.45,1.51,.169,.202,'Alloy')
for k in range(12):
 c=k*pi/6;arc([(1.50,.173),(1.55,.208),(1.669,.204),(1.727,.174),(1.733,.134),(1.68,.128)],'Alloy' if k%4 else 'Graphite',c-.247,c+.247,7)
arc([(1.68,.130),(1.615,.114),(1.58,.096),(1.57,.060)],'Carbon')
for y,r in [(1.702,.139),(1.627,.118),(1.589,.104)]:ring(y,y+.024,r,r+.006,'Copper')
arc([(1.645,.123),(1.644,.113)],'Charge');arc([(1.604,.105),(1.602,.093)],'Charge')
arc([(1.581,.096),(1.566,.076),(1.559,.044),(1.558,.001)],'Lens')
for s in (-1,1):m.tube([(s*.14,-.12,-.12),(s*.22,.03,-.22),(s*.184,.45,-.20),(s*.13,.68,-.15)],.021,'Carbon',14)
# A small foundry marking follows one of the cylindrical upper shroud panels.
for k in (0,3):
 theta=k*pi/3+.05;w=.28
 pts=[point(theta-w,.01,.315),point(theta-w,.27,.297),point(theta+w,.27,.297),point(theta+w,.01,.315)]
 m.poly(pts,'Stamp',[(0,1),(1,1),(1,0),(0,0)])
# Luminous plasma at the focus of the recessed lens, on its own UV square.
m.poly([(-.095,1.585,-.095),(-.095,1.585,.095),(.095,1.585,.095),(.095,1.585,-.095)],'Iris',[(0,1),(0,0),(1,0),(1,1)])
m.save('SM_Line_ArcForearm')
# Unit cylinder on local Z with independent longitudinal coordinates for the light filaments.
m=Mesh()
for j in range(36):
 z0=j/36-.5;z1=(j+1)/36-.5
 for k in range(48):
  a=k*2*pi/48;b=(k+1)*2*pi/48
  m.poly([(.5*cos(a),.5*sin(a),z0),(.5*cos(b),.5*sin(b),z0),(.5*cos(b),.5*sin(b),z1),(.5*cos(a),.5*sin(a),z1)],'Core',[(k/48,j/36),((k+1)/48,j/36),((k+1)/48,(j+1)/36),(k/48,(j+1)/36)],True)
m.save('SM_Line_IonColumn')

