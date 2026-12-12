"""Make the hinged tread, the stationary heel block, clevis and cab deck at Kiln Gate."""
from pathlib import Path
root=Path(__file__).resolve().parents[1]
shared=(root.parent/'DreamsTunnel/Authoring/tunnel.py').read_text()
exec(shared[:shared.index('def arch(')])
out=root/'Source'
g=Batch()
# A pressed-steel shoe with clipped corners. Its underside nests over the fixed stop.
profile=[(-.049,-.071),(-.035,-.091),(.279,-.091),(.303,-.070),(.303,.070),(.279,.091),(-.035,.091),(-.049,.071)]
z=lambda x:.002-.022*x
profile=[(.025+.80*x,.78*y-.19*x) for x,y in profile]
top=[(x,y,z(x)) for x,y in profile];bottom=[(x,y,z(x)-.012) for x,y in profile]
g.face(top,'RailSkirt');g.face(bottom[::-1],'Iron')
for i in range(8):
 k=(i+1)%8;g.face([top[i],bottom[i],bottom[k],top[k]],'TrainNickel')
for i in range(6):
 x=.035+.038*i
 for sign in (-1,1):
  a=(x,sign*.060-.19*x,z(x)+.001);b=(x+.014,sign*.009-.19*x,z(x+.014)+.001);tube(a,b,.0028,'TrainNickel',8)
tube((0,-.106,-.011),(0,.106,-.011),.009,'Iron',16)
g.save('SM_KG_TractionTread')
g=Batch()
# The floor pan meets the original deck. The heel support has a fixed rubber top.
box((.058,-.026,-.060),(.53,.283,.035),'RailSkirt')
box((-.070,0,-.022),(.15,.146,.060),'Iron')
box((-.068,0,.012),(.133,.137,.014),'CabLining')
for sign in (-1,1):
 box((.0,sign*.107,-.012),(.062,.018,.074),'Iron')
 tube((0,sign*.096,-.01),(0,sign*.121,-.01),.015,'TrainNickel',18)
 for x in (-.18,.29):
  tube((x,sign*.108-.026,-.043),(x,sign*.108-.026,-.038),.0095,'TrainNickel',8)
 for i in range(13):
  x=-.195+i*.039
  tube((x,sign*.096-.026,-.042),(x+.021,sign*.123-.026,-.042),.0028,'TrainNickel',8)
g.save('SM_KG_HeelStop')
