from pathlib import Path
import bpy,math
from math import cos,sin,pi
here=Path(__file__).resolve().parent;base=here.parents[1]/'SpyderTunnel/Authoring/bore.py';env={'__file__':str(base)};exec(base.read_text().split('b=Mesh()')[0],env);env['src']=here.parent/'Source/Relief';Mesh=env['Mesh'];m=Mesh()
# Crown, armored brow and recessed smoked faceplate on the city issue helmet.
for j in range(10):
 for i in range(32):
  mat='Graphite' if j<7 else 'Iron'
  def pt(j,i):
   lat=.04+(pi/2+.38)*j/10;a=2*pi*i/32
   return (.122*sin(lat)*cos(a),.138*sin(lat)*sin(a),.137*cos(lat))
  m.poly([pt(j,i),pt(j+1,i),pt(j+1,i+1),pt(j,i+1)],mat,smooth=True)
for j in range(4):
 for i in range(16):
  def pt(j,i):
   a=(i/16-.5)*2.34;return (.113*sin(a),.146*cos(a)+.012,.029-.021*j-.015*abs(sin(a)))
  m.poly([pt(j,i),pt(j+1,i),pt(j+1,i+1),pt(j,i+1)],'Visor' if j!=0 else 'Steel',smooth=True)
for side in [-1,1]:
 m.tube([(side*.102,-.015,-.011),(side*.128,-.015,-.011)],.058,'Rubber',20)
 m.box((side*.116,.013,.035),(.025,.069,.022),'UnitStripe')
m.box((0,.11,-.063),(.085,.048,.045),'Graphite');m.save('SM_Line_Helmet')
m=Mesh()
# Low-profile ribbed carrier and service pouches, for a readably clothed silhouette.
for s in [-1,1]:
 m.box((s*.128,.065,.015),(.067,.051,.366),'Fabric')
 m.box((s*.129,.091,.052),(.072,.024,.042),'Steel')
for j in range(3):m.box((0,.10,.01-j*.051),(.276,.048,.045),'Graphite')
for k in [-1,0,1]:
 m.box((k*.091,.124,-.10),(.080,.073,.111),'Fabric');m.box((k*.091,.162,-.083),(.078,.012,.028),'Iron')
m.box((-.073,.103,.137),(.076,.023,.024),'UnitStripe');m.save('SM_Line_Carrier')

