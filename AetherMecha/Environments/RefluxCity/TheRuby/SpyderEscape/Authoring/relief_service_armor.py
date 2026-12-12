"""Build the fitted exchange uniform in the cast's common VRoid bind space (metres)."""
import math
from math import sin,cos,pi
def dress(piece,materials):
 H='J_Bip_C_Head';C='J_Bip_C_UpperChest';chest='J_Bip_C_Chest';hip='J_Bip_C_Hips'
 def grid(name,rows,bone,slot,reverse=False):
  n=len(rows[0]);fs=[]
  for j in range(len(rows)-1):
   for k in range(n-1):
    a=j*n+k;q=(a,a+1,a+1+n,a+n);fs.append(q[::-1] if reverse else q)
  return piece(name,[p for row in rows for p in row],fs,bone,slot,smooth=True)
 def shell(name,fn,bone,slot,nu=48,nv=6,rev=False):
  return grid(name,[[fn(i/nu,j/nv) for i in range(nu+1)] for j in range(nv+1)],bone,slot,rev)
 # A very shallow wrap keeps the face legible in the down position.
 def glass(a,v,depth=0):
  co=cos(a);x=(.130+depth)*sin(a);y=-.006-(.158+.004*sin(pi*v)+depth)*co
  upper=1.637+.040*co;lower=1.561-.018*co+.016*(1-co)**2
  return (x,y,lower+(upper-lower)*v)
 arc=lambda u:(2*u-1)*1.48
 shell('Wraparound transparent amber laminate',lambda u,v:glass(arc(u),v),H,'Visor',72,14)
 for name,h,d,slot in [('Lower lens seal',0,.002,'Gasket'),('Upper roll seal',.96,.0032,'Gasket'),('Hem of shield',.019,.0034,'Nickel')]:
  shell(name,lambda u,v,h=h,d=d:glass(arc(u),h+.027*v,d),H,slot,72,2)
 def patch(name,points,bone,slot,depth=.004):
  # Front polygon, inset facet, short bevel and closed side wall.
  cx=sum(x for x,y,z in points)/len(points);cz=sum(z for x,y,z in points)/len(points);n=len(points)
  rings=[[(x,y+depth,z) for x,y,z in points],points,[(cx+.95*(x-cx),y-depth*.72,cz+.93*(z-cz)) for x,y,z in points]]
  faces=[tuple(range(2*n,3*n))]
  for j in range(2):
   for i in range(n):k=(i+1)%n;faces.append((j*n+i,j*n+k,(j+1)*n+k,(j+1)*n+i))
  piece(name,sum(rings,[]),faces,bone,slot)
 def form(name,x,z,w,h,y,bone,slot='Ceramic',drop=0.,curve=.022):
  poly=[(-.73,-.98),(0,-1-drop),(.76,-.98),(1,-.56),(.94,.76),(.66,1),(-.65,1),(-.94,.76),(-1,-.56)]
  patch(name,[(x+px*w,y+curve*px**2,z+pz*h) for px,pz in poly],bone,slot)
 for side in (-1,1):
  a=1.46*side;xx,yy,zz=glass(a,.53,.007)
  # Earpiece outside the curved return.
  shell('Shield pivot',lambda u,v:(xx+side*.013*sin(pi*v),yy+.030*sin(pi*v)*cos(2*pi*u),zz+.041*sin(pi*v)*sin(2*pi*u)),H,'Ceramic',32,14)
  patch('Cheek sweep',[(side*.107,-.080,1.566),(side*.129,-.042,1.596),(side*.133,-.026,1.541),(side*.091,-.084,1.512),(side*.073,-.108,1.525)],H,'Gasket')
 # Nested cuirass leaves and the ribbed abdominal flex panel. Their widths follow the shell underneath.
 for j,(z,r,front) in enumerate([(1.131,.134,.199),(1.180,.150,.202),(1.226,.159,.207),(1.270,.169,.209),(1.319,.173,.204),(1.365,.159,.193)]):
  half=.030 if j<2 else .037
  rows=[]
  for v,d in [(0,0),(.08,.004),(.20,.008),(.82,.008),(1,0)]:
   row=[]
   for k in range(33):
    p=(k-16)/16;ap=abs(p)
    row.append((r*p,-front+.072*ap**1.8-d,z+half*(2*v-1)+.020*ap))
   rows.append(row)
  grid('Cuirass leaf %d'%j,rows,chest if j<3 else C,'Gasket' if j<2 else 'Ceramic')
 for sg in (-1,1):
  name='J_Bip_'+('L' if sg>0 else 'R')+'_'
  form('Load strap',sg*.137,1.379,.022,.069,-.160,C,'Canvas',curve=.005)
  form('Strap keeper',sg*.136,1.362,.026,.014,-.169,C,'Nickel',curve=.004)
  form('Folded belt pocket',sg*.132,1.044,.042,.053,-.162,hip,'Canvas',curve=.008)
  form('Pocket flap',sg*.132,1.070,.044,.020,-.169,hip,'Gasket',.23,.007)
  # Across the T-pose arm the long axis of each hinged segment follows X.
  def armwrap(label,xa,xb,cy,cz,r0,r1,bone,slot,arc0,arc1):
   def pt(u,v):
    a=arc0+(arc1-arc0)*u;r=r0+(r1-r0)*v
    lip=.0028*sin(min(1,min(v,1-v)*18)*pi/2)
    return (sg*(xa+(xb-xa)*v),cy-(r+lip)*sin(a),cz+(r+lip)*cos(a))
   shell(label,pt,bone,slot,36,12,sg<0)
  # The skinned gusset underneath these rigid bracers is shared across the elbow.
  armwrap('Shoulder lames',.142,.245,-.013,1.407,.095,.077,name+'UpperArm','Ceramic',-1.7,1.94)
  armwrap('Humeral band',.230,.273,-.014,1.404,.078,.066,name+'UpperArm','Gasket',-1.76,1.89)
  armwrap('Bracer',.389,.561,-.009,1.396,.063,.048,name+'LowerArm','Ceramic',-1.36,2.12)
  for xa,r in [(.397,.065),(.549,.050)]:armwrap('Bracer hem',xa,xa+.011,-.009,1.396,r,r,name+'LowerArm','Gasket',-1.39,2.13)
  form('Knee cop',sg*.064,.565,.068,.074,-.080,name+'LowerLeg','Ceramic',.08,.021)
  form('Greave',sg*.057,.362,.064,.145,-.074,name+'LowerLeg','Ceramic',.19,.021)
  for z in (.276,.455):form('Greave trap',sg*.057,z,.064,.010,-.081,name+'LowerLeg','Gasket',curve=.021)
  for z in (.962,.923):form('Thigh pocket pleat',sg*.136,z,.051,.020,-.123,name+'UpperLeg','Canvas',curve=.008)
 form('Service belt clasp',0,1.063,.040,.026,-.212,hip,'Nickel',curve=.004)
