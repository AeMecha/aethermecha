from pathlib import Path
import numpy as np,math
here=Path(__file__).resolve().parent;lib=here.parents[1]/'SpyderTunnel/Authoring/bore.py';e={'__file__':str(lib)};exec(lib.read_text().split('b=Mesh()')[0],e);e['src']=here.parent/'Source/Relief';m=e['Mesh']()
# Vertical feed and elbow, flange retained on the broken outlet.
m.tube([(-.52,0,6.25),(-.52,0,3.16),(-.50,0,2.96),(-.44,0,2.80),(-.33,0,2.70),(-.17,0,2.65)],.155,'Pipe',28)
for z in (3.,3.25,4.46,5.32):
 m.tube([(-.52,0,z-.04),(-.52,0,z+.04)],.197,'Clamp',28)
m.tube([(-.188,0,2.65),(-.14,0,2.65)],.22,'Clamp',40)
for i in range(10):
 a=i*math.tau/10;m.tube([(-.193,.186*math.cos(a),2.65+.186*math.sin(a)),(-.12,.186*math.cos(a),2.65+.186*math.sin(a))],.022,'Pipe',6)
for i in range(32):
 a=i*math.tau/32;b=(i+1)*math.tau/32;p=lambda j,t,r:(t,r*math.cos(j),2.65+r*math.sin(j));u=.014+.04*math.sin(a*6.);v=.014+.04*math.sin(b*6.)
 m.poly([p(a,-.15,.156),p(b,-.15,.156),p(b,v,.156),p(a,u,.156)],'Pipe')
 m.poly([p(a,u,.156),p(b,v,.156),p(b,v,.132),p(a,u,.132)],'Clamp')
 m.poly([p(a,-.15,.132),p(a,u,.132),p(b,v,.132),p(b,-.15,.132)],'Pipe')
m.save('SM_LockNine_TornMain')
