"""Pattern the night desk jacket on the correspondent's chest and collar measurements."""
from pathlib import Path
base=Path(__file__).resolve().parents[1]
library=(base.parent/'DreamsTunnel/Authoring/tunnel.py').read_text()
exec(library[:library.index('def arch(')])
out=base/'Source';g=Batch()
# z, shoulder half-width, front and back radii, crest drop, collar centre y.
pattern=[(1.067,.120,.118,.102,0,0),(1.152,.132,.149,.091,0,0),
         (1.205,.156,.142,.083,0,0),(1.257,.163,.110,.089,.009,0),
         (1.306,.145,.084,.082,.031,0),(1.323,.064,.060,.067,.006,.009),
         (1.351,.055,.054,.065,.005,.010),(1.354,.055,.054,.065,.005,.010)]
def point(row,t):
    z,w,f,b,drop,y=row
    return V((w*sin(t),y-(f if cos(t)>0 else b)*cos(t),z-drop*sin(t)**2))
count=96
for j,(a,b) in enumerate(zip(pattern,pattern[1:])):
    for i in range(count):
        t=i*2*pi/count;k=(i+1)*2*pi/count
        mat='FieldTwill' if j<4 else 'FieldBinding' if j<6 else 'FieldSeam'
        if j<5 and (i in (5,6,7,8,9,10,11,12) or i in range(81,90)):mat='FieldBinding'
        g.face([point(a,t),point(a,k),point(b,k),point(b,t)],mat)
def welt(pts,r,mat):cable(pts,r,mat,10)
welt([point(row, -.18 if j<3 else -.18+(j-2)*.105)+V((0,-.0014,0)) for j,row in enumerate(pattern)],.00175,'FieldSeam')
for side in [-1,1]:
    welt([point(pattern[j],side*t)+V((0,-.001,0)) for j,t in [(1,.62),(2,.71),(3,.88),(4,1.10)]],.001,'FieldSeam')
# Flush jade and enamel badge, sitting tangent to the left chest.
center=point(pattern[2],.54)+V((0,-.003,0))
across=V((.89,.45,0)); up=V((0,.35,.94))
for k,(x,z,w,h,mat) in enumerate([(0,0,.043,.015,'FieldBinding'),(-.012,0,.0035,.009,'FieldSignal'),(-.005,0,.002,.009,'FieldSignal'),(.006,.002,.012,.002,'FieldSeam'),(.004,-.002,.008,.0015,'FieldSeam')]):
    at=center+across*x+up*z+V((0,-k*.00035,0))
    g.face([at+across*(a*w)+up*(b*h) for a,b in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]],mat)
g.save('SM_RCN_FieldJacket')
