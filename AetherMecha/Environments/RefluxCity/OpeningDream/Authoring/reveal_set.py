"""Practical arc-lamp housings and the foreground dripstone used for the furnace reveal."""
from pathlib import Path
root=Path(__file__).resolve().parents[1]
src=(root.parent/'DreamsTunnel/Authoring/tunnel.py').read_text()
exec(src[:src.index('def arch(')]);out=root/'Source';g=Batch()
# Lens and yoke share a pivot. The spot points along the native +X axis.
tube((-.70,0,0),(-.23,0,0),.31,'Iron',16,.39)
tube((-.23,0,0),(-.04,0,0),.44,'Oxide',16)
tube((-.04,0,0),(.025,0,0),.39,'Brass',20)
tube((.028,0,0),(.047,0,0),.325,'Amber',24)
for y in [-.43,.43]:
 box((-.37,y,-.16),(.18,.12,.66),'Iron')
 tube((-.36,y-.09,-.04),(-.36,y+.09,-.04),.12,'Brass',10)
box((-.35,0,-.52),(.24,.94,.16),'Iron')
for y in [-.19,0,.19]:box((.058,y,0),(.026,.019,.52),'Iron')
g.save('SM_ShiftFlood')
# Reuse the karst surface builder and the same continuous ceiling field.
import ast
source=(root/'Authoring/cavern.py').read_text();tree=ast.parse(source)
import bpy,math,random
from mathutils import noise,Vector
for item in tree.body:
 if isinstance(item,(ast.FunctionDef,ast.ClassDef)) and item.name in ['field','ceiling','Surface','pendant']:
  exec(compile(ast.Module(body=[item],type_ignores=[]),'cavern.py','exec'))
s=Surface();x,y=-3.6,14.2;z=ceiling(x,y)+4.
pendant(s,x,y,z,z+6.1,5.5,24138)
for k,(dx,dy,w,bottom) in enumerate([(-1.6,.7,1.2,3.2),(-2.4,.34,.82,7.4),(.7,.72,.83,1.1),(1.37,-.51,1.09,4.9)]):
 pendant(s,x+dx,y+dy,z,z-bottom,w,151+k,True)
# Shape the near lip so the furnace mouth clears it at the music accent.
def shear(p):
 x,y,z=p;z=z*(1.+23./60.)-23.
 if z<-5.7:z=-5.7-8.5*(1.-math.exp((z+5.7)/8.5))
 return (1.65*x+3.44,y,z)
s.p=[shear(p) for p in s.p];s.save('SM_RevealFissure','Flowstone')
g=Batch();box((0,.28,0),(6.2,.83,2.95),'Iron')
box((0,-.18,0),(5.67,.10,2.39),'Firebox')
for x in [-2.86,2.86]:box((x,-.31,0),(.18,.48,2.66),'Brass')
for z in [-1.30,1.30]:box((0,-.28,z),(5.87,.49,.17),'Oxide')
for j in range(15):box((-2.74+j*.391,-.28,0),(.055,.17,2.42),'Iron')
for x in [-2.94,2.94]:
 for z in [-1.25,-.65,0,.65,1.25]:tube((x,-.11,z),(x,-.37,z),.094,'Brass',8)
g.save('SM_FurnaceMouth')
g=Batch();box((0,0,0),(5.48,.13,.42),'Oxide');box((0,-.083,.144),(5.45,.07,.065),'Brass')
g.save('SM_FurnaceLouvre')

