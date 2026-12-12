"""EX-47E castings in the Lantern rig's local hard-point coordinate systems (metres)."""
import sys,math,bmesh,bpy,json
from math import sin,cos,pi,tau
from pathlib import Path
from mathutils import Vector as V
here=Path(__file__).resolve().parent;sys.path.insert(0,str(here.parent))
from walker_hatch import PIVOT,lower_pin,upper_pin
root=here.parents[1];out=root/'Source/EX47E'
shared=(root.parent/'DreamsTunnel/Authoring/tunnel.py').read_text()
exec(shared[shared.index('class Batch:'):shared.index('def arch(')])
bpy.ops.wm.read_factory_settings(use_empty=True)
out.mkdir(exist_ok=True)
parts={};g=Batch()
colors={'Porcelain':(.61,.56,.48),'Badge':(.5,.4,.25),'Steel':(.16,.175,.18),'Graphite':(.043,.049,.053),'Rubber':(.018,.018,.019),'Chrome':(.54,.58,.60),'Amber':(1,.19,.013),'LampGlass':(.95,.83,.65),'Coolant':(1,.14,.002),'Sleeve':(.7,.28,.04),'Stripe':(.81,.31,.038),'Windshield':(.15,.23,.26),'Visor':(.023,.032,.038),'Display':(.36,.12,.02),'Warning':(.85,.4,.03),'Fabric':(.07,.064,.056)}
def save(name):
 global g
 m=bpy.data.meshes.new(name);m.from_pydata(g.v,[],g.faces);m.update()
 for label in g.materials:
  mat=bpy.data.materials.get(label) or bpy.data.materials.new(label);mat.diffuse_color=(*colors[label],1);m.materials.append(mat)
 m.polygons.foreach_set('material_index',g.mi)
 uv=m.uv_layers.new(name='Machined');uv.data.foreach_set('uv',[c for p in g.uv for c in p])
 bm=bmesh.new();bm.from_mesh(m);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000012)
 for f in bm.faces:f.smooth=True
 for e in bm.edges:e.smooth=e.is_manifold and e.calc_face_angle(0.)<.55
 bm.to_mesh(m);bm.free();m.update()
 obj=bpy.data.objects.new(name,m);bpy.context.collection.objects.link(obj)
 bevel=obj.modifiers.new('Tool radius','BEVEL');bevel.width=.0035;bevel.segments=3;bevel.limit_method='ANGLE';bevel.angle_limit=.55;bevel.harden_normals=True
 normal=obj.modifiers.new('Cast face normals','WEIGHTED_NORMAL');normal.keep_sharp=True
 bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj
 assert bpy.ops.export_scene.fbx(filepath=str(out/('SM_EX47E_'+name+'.fbx')),use_selection=True,object_types={'MESH'},bake_anim=False,axis_forward='-Y',axis_up='Z',mesh_smooth_type='FACE')=={'FINISHED'}
 parts[name]=obj;g=Batch()
def ringrect(w,d):
 return [(a*w,b*d) for a,b in [(-.75,-1),(.73,-1),(1,-.64),(1,.70),(.69,1),(-.66,1),(-1,.70),(-1,-.67)]]
def casting(rows,m):
 rings=[[(x+a,y+b,z) for a,b in ringrect(w,d)] for z,x,y,w,d in rows]
 g.face(rings[0][::-1],m);g.face(rings[-1],m)
 for a,b in zip(rings,rings[1:]):
  for i in range(len(a)):g.face((a[i-1],a[i],b[i],b[i-1]),m)
def front(poly,y,thick,mat):
 a=[(x,y,z) for x,z in poly];b=[(x,y+thick,z) for x,z in poly]
 if (V(a[1])-V(a[0])).cross(V(a[2])-V(a[0])).y>0:a.reverse();b.reverse()
 g.face(a,mat);g.face(b[::-1],mat)
 for i in range(len(a)):g.face((a[i-1],b[i-1],b[i],a[i]),mat)
def plate(x,y,z,w,h,m,clip=.14,depth=.025):
 xy=[(-1+clip,-1),(1-clip,-1),(1,-1+clip),(1,1-clip),(1-clip,1),(-1+clip,1),(-1,1-clip),(-1,-1+clip)]
 front([(x+a*w*.5,z+b*h*.5) for a,b in xy],y,depth,m)
def faceplate(x,y,z,w,h,m):g.face([(x-w/2,y,z-h/2),(x+w/2,y,z-h/2),(x+w/2,y,z+h/2),(x-w/2,y,z+h/2)],m,[(0,0),(1,0),(1,1),(0,1)])
def bolt(p,axis=(0,-1,0),r=.014):
 p=V(p);v=V(axis).normalized()
 tube(p,p+v*r*.20,r*1.19,'Graphite',16);tube(p+v*r*.14,p+v*r*.58,r,'Chrome',6);tube(p+v*r*.57,p+v*r*.61,r*.38,'Graphite',6)
def joint(center,r,w):
 x,y,z=center
 for k,radius,depth,m in [(0,r,w,'Graphite'),(-.48,r*.94,.037,'Steel'),(.48,r*.94,.037,'Steel'),(-.55,r*.68,.026,'Chrome'),(.55,r*.68,.026,'Chrome'),(-.59,r*.55,.034,'Graphite'),(.59,r*.55,.034,'Graphite')]:
  a=x+k*w;tube((a-depth/2,y,z),(a+depth/2,y,z),radius,m,40)
 for s in [-1,1]:
  for j in range(6):
   a=j*tau/6;bolt((x+s*w*.60,y+r*.40*cos(a),z+r*.40*sin(a)),(s,0,0),r*.063)
def smooth_path(points,steps=8):
 p=list(map(V,points));result=[]
 for i,(b,c) in enumerate(zip(p,p[1:])):
  a=p[max(0,i-1)];d=p[min(len(p)-1,i+2)]
  for j in range(steps):
   t=j/steps;result.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t))
 return result+[p[-1]]
def sweep(pts,r,mat,n=16):
 pts=list(map(V,pts));rings=[];dist=[0.];prev=None
 for i,p in enumerate(pts):
  axis=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
  if prev is None:prev=axis.cross(V((0,0,1)) if abs(axis.z)<.8 else V((0,1,0))).normalized()
  u=(prev-axis*prev.dot(axis)).normalized();v=axis.cross(u);prev=u
  rings.append([p+r*(cos(tau*j/n)*u+sin(tau*j/n)*v) for j in range(n)])
  if i:dist.append(dist[-1]+(p-pts[i-1]).length)
 for i,(a,b) in enumerate(zip(rings,rings[1:])):
  for j in range(n):
   k=(j+1)%n;g.face((a[j],a[k],b[k],b[j]),mat,[(dist[i],j/n),(dist[i],(j+1)/n),(dist[i+1],(j+1)/n),(dist[i+1],j/n)])
 g.face(rings[0][::-1],mat);g.face(rings[-1],mat)
def rail(pts,r,mat):sweep(smooth_path(pts,5),r,mat,16)
def fluid(pts,r,spacing=.175):
 ps=smooth_path(pts,9);sweep(ps,r*.88,'Coolant',24);sweep(ps,r,'Sleeve',28)
 traveled=0.;next_ring=spacing
 for i in range(1,len(ps)):
  axis=(ps[i]-ps[i-1]).normalized();traveled+=(ps[i]-ps[i-1]).length
  if traveled>=next_ring:
   c=ps[i];tube(c-axis*.008,c+axis*.008,r*1.095,'Steel',24);next_ring+=spacing
 for i,j in [(0,1),(-1,-2)]:
  a=ps[i];v=(ps[j]-a).normalized()
  for t,d,rad,mat in [(-.034,.048,1.46,'Graphite'),(.012,.014,1.30,'Chrome'),(.026,.020,1.24,'Steel')]:
   tube(a+v*t,a+v*(t+d),r*rad,mat,12 if mat=='Steel' else 24)
def vents(x,y,z,w,h,rows,hot=True):
 plate(x,y,z,w,h,'Graphite')
 for j in range(rows):
  zz=z-h*.33+(h*.66)*j/max(1,rows-1)
  plate(x,y-.007,zz,w*.76,h/(rows*2.55),'Amber' if hot else 'Steel')
  box((x,y-.015,zz+h/(rows*3.6)),(w*.80,.023,.011),'Steel')
def hazard(x,y,z,w,h):
 plate(x,y,z,w,h,'Stripe')
 for i in range(3):
  cx=x+(i-1)*w*.26
  front([(cx-.10*w,z-.44*h),(cx+.03*w,z-.44*h),(cx+.19*w,z+.44*h),(cx+.06*w,z+.44*h)],y-.002,.002,'Graphite')
def domepanel(cx,cy,cz,rx,ry,rz,a,b):
 return (cx+rx*cos(b)*cos(a),cy+ry*cos(b)*sin(a),cz+rz*sin(b))
# Low armoured tub, raised seat, full footwell and a compact rear thermal cassette.
casting([(-.22,0,-.08,.41,.52),(-.19,0,-.095,.57,.68),(-.154,0,-.09,.60,.690)],'Graphite')
casting([(-.148,0,.12,.37,.22),(.08,0,.13,.40,.245),(.25,0,.13,.31,.196)],'Graphite')
casting([(.18,0,.25,.45,.29),(.36,0,.35,.56,.32),(1.32,0,.37,.57,.30),(1.58,0,.34,.48,.24),(1.68,0,.28,.40,.22)],'Graphite')
casting([(.26,0,-.11,.26,.29),(.32,0,-.09,.318,.31),(.38,0,-.09,.29,.30)],'Fabric')
casting([(.35,0,.125,.25,.105),(.51,0,.14,.32,.12),(1.07,0,.16,.32,.10),(1.23,0,.16,.24,.10)],'Fabric')
plate(0,.045,1.31,.36,.19,'Rubber');box((0,.15,1.27),(.18,.08,.21),'Steel')
for s in [-1,1]:
 rail([(s*.29,.10,1.13),(s*.23,.006,1.08),(s*.18,-.02,.79),(s*.13,-.077,.55)],.026,'Fabric')
 for y in [-.48,-.33]:
  box((s*.19,y,-.148),(.145,.144,.025),'Steel')
  for j in range(4):box((s*.19,y-.044+j*.029,-.131),(.138,.012,.009),'Rubber')
 # Longerons and anchors outside the existing motion envelope of the pilot.
 rail([(s*.47,-.74,.07),(s*.62,-.61,.27),(s*.71,-.35,.74),(s*.72,-.25,1.36),(s*.55,-.13,1.59)],.074,'Graphite')
 rail([(s*.48,-.71,.12),(s*.60,-.61,.30),(s*.675,-.42,.62)],.022,'Chrome')
 px,py,pz=lower_pin(s)
 for offset in [-.078,.079]:
  tube((px+offset,py+.15,pz-.13),(px+offset,py,pz),.040,'Steel',20)
  tube((px+offset-.012,py,pz),(px+offset+.012,py,pz),.065,'Graphite',32)
 # Shoulders have a continuous load path into the frame.
 joint((s*.88,.07,1.31),.205,.54)
 casting([(1.16,s*.94,.08,.20,.23),(1.28,s*.96,.06,.29,.315),(1.51,s*.95,.06,.285,.31),(1.63,s*.91,.07,.21,.225)],'Porcelain')
 vents(s*.966,-.259,1.414,.325,.214,4)
 for dx in [-.18,.18]:bolt((s*.966+dx,-.254,1.53))
 for j in range(4):box((s*1.228,.0+j*.065,1.37),(.029,.025,.155),'Graphite')
 tube((s*.89,-.26,1.59),(s*.89,-.26,1.83),.109,'Graphite',36)
 tube((s*.89,-.26,1.77),(s*.89,-.26,1.85),.128,'Steel',32)
 rail([(s*.89,-.26,1.64),(s*.89,-.125,1.59),(s*.89,.04,1.51)],.075,'Steel')
 # Fixed roof lights are separate from the two steerable shoulder optics.
 rail([(s*.43,.07,1.54),(s*.41,-.005,1.77),(s*.32,-.175,1.85)],.052,'Steel')
 plate(s*.31,-.236,1.842,.434,.157,'Graphite',depth=.153)
 plate(s*.31,-.251,1.842,.386,.115,'Steel')
 plate(s*.31,-.26,1.842,.330,.075,'LampGlass')
 for j in [-1,1]:bolt((s*.31+j*.195,-.257,1.842),r=.010)
 # Powered feed to pelvis and rear heat exchanger jacket.
 fluid([(s*.40,.57,1.12),(s*.59,.51,.97),(s*.683,.11,.84),(s*.68,-.14,.52),(s*.53,-.40,.32)],.049)
 fluid([(s*.51,-.39,.34),(s*.54,-.62,.20),(s*.375,-.748,.033),(s*.17,-.751,-.012)],.050)
 rail([(s*.44,.62,1.51),(s*.60,.67,1.32),(s*.67,.60,1.05)],.039,'Rubber')
 # Gunmetal steering-stick pedestal.
 tube((s*.49,-.25,.31),(s*.308,-.344,.39),.034,'Steel',24)
 tube((s*.308,-.344,.376),(s*.308,-.344,.412),.049,'Graphite',32)
# Shallow central enclosure and twin heat exchangers behind the operator.
casting([(.10,0,.48,.27,.20),(.24,0,.53,.43,.245),(1.18,0,.53,.45,.25),(1.39,0,.50,.37,.22)],'Steel')
for s in [-1,1]:
 casting([(.24,s*.305,.66,.11,.10),(.37,s*.30,.69,.156,.124),(1.18,s*.30,.67,.152,.129),(1.31,s*.29,.63,.12,.085)],'Graphite')
 for j in range(11):
  z=.39+j*.069;box((s*.299,.799,z),(.257,.046,.031),'Chrome')
  if j%3==0:box((s*.30,.815,z-.026),(.174,.015,.013),'Amber')
 for z in [.30,1.23]:bolt((s*.299,.815,z),(0,1,0),.019)
 fluid([(s*.18,.71,.41),(s*.215,.786,.53),(s*.205,.785,.98),(s*.14,.685,1.17)],.038)
casting([(.38,0,.75,.145,.073),(.46,0,.77,.19,.089),(.90,0,.77,.19,.088),(1.,0,.74,.13,.065)],'Porcelain')
for j in range(4):box((0,.858,.62+j*.052),(.22,.012,.009),'Graphite')
box((0,.861,.826),(.129,.014,.023),'Amber')
# Single adjustable service display, hood and elbow joint; glass faces inboard towards the eyes.
panel_center=(.346,-.565,.995)
rail([(.50,-.31,.47),(.488,-.407,.68),(.418,-.475,.76),(.346,-.561,.95)],.023,'Steel')
joint((.423,-.475,.765),.042,.064)
u=V((-.949,-.315,0));v=V((.064,-.193,.979));normal=u.cross(v).normalized();c=V(panel_center)
def display_rect(w,h,offset,mat,back=False):
 ctr=c+normal*offset
 p=[ctr+u*(i*w/2)+v*(j*h/2) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 g.face(p[::-1] if back else p,mat,[(0,0),(1,0),(1,1),(0,1)]);return p
p=display_rect(.327,.224,0.,'Graphite');q=display_rect(.327,.224,-.032,'Steel',True)
for j in range(4):g.face((p[j-1],q[j-1],q[j],p[j]),'Graphite')
display_rect(.296,.186,.002,'Display')
for j in range(5):
 a=c-normal*.034+v*((j-2)*.023)
 tube(a-u*.111,a+u*.111,.0045,'Graphite',12)
for i in [-1,1]:
 for j in [-1,1]:bolt(c-normal*.034+u*i*.139+v*j*.084,-normal,.006)
save('Carriage')
# New bumper and castellated access lid. Small hazard emblem on the lower front.
casting([(-.15,0,-.48,.244,.18),(-.07,0,-.55,.38,.194),(.09,0,-.60,.43,.185),(.20,0,-.64,.34,.11)],'Porcelain')
faceplate(0,-.795,.04,.16,.134,'Warning')
for s in [-1,1]:
 bolt((s*.279,-.766,.092),r=.018);bolt((s*.23,-.751,-.06),r=.015)
save('ShinGuard')
# Wide curved windscreen with rounded corners, rubber double seal and an external sill.
def pane(x,t):
 w=.554-.103*t*t-.09*max(0,1-t/.13)**2-.095*max(0,(t-.88)/.12)**2
 y=-.038-.425*t-.105*sin(pi*t)-.114*(1-x*x)
 return V((x*w,y,-1.43*t+.033*x*x*t))
for j in range(28):
 for i in range(38):
  x=i/19-1;t=j/28
  g.face([pane(x,t),pane(x+1/19,t),pane(x+1/19,t+1/28),pane(x,t+1/28)],'Windshield')
for s in [-1,1]:
 edge=[pane(s,j/44) for j in range(45)]
 sweep(edge,.043,'Graphite',22)
 sweep([p+V((s*.009,-.019,0)) for p in edge],.021,'Steel',18)
 for top,end in [(.095,.39),(.58,.88)]:
  sweep([pane(s,top+(end-top)*j/19)+V((-s*.020,-.032,0)) for j in range(20)],.008,'Amber',10)
 up=V(upper_pin(s));match=pane(s,-up.z/1.43)
 tube(match,up,.039,'Steel',28);tube(up-V((.058,0,0)),up+V((.058,0,0)),.043,'Graphite',28)
 for t in [.10,.48,.88]:
  x,y,z=pane(s,t);bolt((x,y-.042,z),r=.012)
for t in [0,1]:
 pts=[pane(-1+j/20,t) for j in range(41)];sweep(pts,.043,'Graphite',24)
 sweep([p+V((0,-.018,0)) for p in pts],.028,'Steel',20)
 for offset in [-.62,-.15,.34]:
  sweep([pane(offset+.25*j/12,t)+V((0,-.041,0)) for j in range(13)],.009,'Amber',12)
for s in [-1,1]:
 p=pane(s*.79,.98);plate(p.x,p.y-.039,p.z,.096,.095,'Graphite')
 tube((s*.22,0,0),(s*.53,0,0),.066,'Steel',32)
tube((-.53,0,0),(.53,0,0),.038,'Chrome',40)
save('Canopy')
# Cylindrical projector optics, rings stay concentric around the pan / tilt pivot.
for y,r,l,m in [(.18,.13,.055,'Steel'),(.14,.171,.067,'Graphite'),(.095,.183,.093,'Steel'),(.015,.181,.11,'Porcelain'),(-.066,.181,.07,'Graphite'),(-.106,.168,.025,'Chrome'),(-.121,.148,.020,'Graphite')]:
 tube((0,y-l*.5,0),(0,y+l*.5,0),r,m,56)
for a in range(10):
 ang=a*tau/10;x=.159*cos(ang);z=.159*sin(ang)
 bolt((x,-.12,z),r=.009)
for rad,y,m in [(.138,-.134,'Steel'),(.131,-.139,'LampGlass'),(.094,-.143,'LampGlass')]:
 tube((0,y+.005,0),(0,y,0),rad,m,64)
for s in [-1,1]:tube((s*.159,0,0),(s*.199,0,0),.059,'Graphite',36)
save('Lamp')
for s in [-1,1]:
 rail([(s*.19,.007,.0),(s*.201,.007,-.123),(s*.141,.015,-.169),(s*.03,.018,-.18)],.026,'Steel')
 bolt((s*.207,.007,0),(s,0,0),.030)
tube((0,.016,-.209),(0,.016,-.161),.093,'Graphite',36)
save('Gimbal')
# Limb armor is kept clear of the coupling, with staggered edges and structural members under it.
for s,side in [(-1,'Port'),(1,'Starboard')]:
 for part,w,d in [('Thigh',.263,.252),('Shin',.241,.235),('UpperArm',.189,.195),('Gauntlet',.225,.205)]:
  leg=part in ('Thigh','Shin');fore=part=='Gauntlet';lower=part in ('Shin','Gauntlet')
  joint((0,.015,-.017),w*.70,2*w*.89)
  casting([(-.918,0,.021,w*.37,d*.39),(-.778,0,.037,w*.57,d*.55),(-.331,0,.048,w*.58,d*.65),(-.146,0,.032,w*.49,d*.60)],'Graphite')
  rows=[(-.86,s*.012,-.016,.54,.52),(-.77,s*.022,-.022,.84,.83),(-.57,s*.018,-.025,.97,1.),(-.32,0,-.006,1.05,1.04),(-.185,0,0,.87,.83)]
  if lower:rows=[(-.91,0,0,.66,.61),(-.79,s*.012,-.014,.76,.78),(-.49,s*.026,-.02,.99,1.04),(-.255,s*.023,-.013,1.09,1.09),(-.16,0,.004,.93,.93)]
  casting([(z,x,y,w*wx,d*dy) for z,x,y,wx,dy in rows],'Porcelain')
  plate(s*w*.12,-d*1.083-.019,-.42,w*1.18,.322,'Graphite',clip=.23)
  plate(s*w*.12,-d*1.083-.029,-.419,w*1.03,.299,'Steel',clip=.24)
  if fore:hazard(s*w*.12,-d*1.083-.042,-.421,w*.95,.219)
  else:vents(s*w*.1,-d*1.083-.046,-.420,w*.82,.196,4 if leg else 3)
  for xc in [-.70,.70]:
   for zz in [-.33,-.59]:bolt((xc*w,-d*.98-.024,zz),r=.012)
  # Separate exposed ram shaft and bellows behind the joint.
  tube((-s*w*.81,.061,-.20),(-s*w*.70,.109,-.62),.045,'Graphite',28)
  tube((-s*w*.70,.109,-.62),(-s*w*.54,.135,-.923),.025,'Chrome',24)
  for i in range(6):
   k=.29+i*.042;tube((-s*w*.79,.073,-k),(-s*w*.79,.076,-k-.014),.048,'Rubber',20)
  # A continuous curved feed runs on the armoured casting's outboard face.
  fluid([(s*w*.61,-.035,-.076),(s*(w+.036),-.084,-.168),(s*(w+.067),-.108,-.326),(s*(w+.037),-.098,-.590),(s*w*.92,-.082,-.782),(s*w*.63,-.061,-.868)],.042 if leg else .032)
  for zz in [-.371,-.651]:
   box((s*(w+.012),-.033,zz),(.058,.126,.040),'Graphite')
  faceplate(-s*w*.24,-d*1.065-.025,-.661,w*.71,.044,'Badge')
  save(part+side)
 # Low segmented load-bearing foot; preserve original sole height and roll points.
 casting([(-.135,0,-.118,.305,.441),(-.105,0,-.141,.374,.486),(-.041,0,-.121,.372,.464),(.040,0,-.082,.30,.393)],'Rubber')
 casting([(-.055,0,-.086,.283,.349),(.026,0,-.095,.338,.374),(.105,0,-.034,.257,.297),(.177,0,.009,.171,.191)],'Steel')
 for j in (-1,0,1):
  casting([(-.091,j*.204,-.429,.095,.173),(-.052,j*.203,-.45,.098,.179),(.027,j*.203,-.44,.098,.165),(.084,j*.192,-.36,.089,.126)],'Porcelain')
  bolt((j*.203,-.572,-.014),r=.011)
 for j in range(6):
  box((s*.337,-.46+j*.146,-.068),(.080,.074,.083),'Graphite')
 joint((0,.065,.142),.126,.405)
 save('Foot'+side)
 # Replaceable wrist palm with four independent finger chains and an opposed thumb.
 casting([(-.218,0,0,.099,.154),(-.161,s*.007,.015,.12,.16),(-.066,0,.009,.121,.146),(.025,0,0,.077,.10)],'Graphite')
 casting([(-.161,s*.092,.01,.038,.12),(-.099,s*.098,.014,.042,.13),(-.037,s*.088,.016,.039,.098)],'Porcelain')
 joint((0,0,.005),.09,.177)
 save('Hand'+side)
# Phalanges point along minus Z, with per-digit pivots supplied by the assembly actor.
for index,(length,r) in enumerate([(.108,.038),(.092,.032),(.073,.028)]):
 joint((0,0,0),r*1.12,r*1.69)
 casting([(-length+.008,0,0,r*.62,r*.66),(-length*.54,0,.002,r*.88,r*.84),(-.018,0,0,r,r*.88)],'Steel')
 box((0,-r*.64,-length*.54),(r*1.27,.018,length*.54),'Rubber')
 if index<2:box((0,r*.73,-length*.49),(r*1.15,.012,length*.44),'Porcelain')
 save('Phalanx'+str(index))
# A sealed pilot helmet on the existing head socket (+X is the optical axis).
def helmetpt(a,b,k=1):
 return V((-.015+.157*k*cos(b)*cos(a),.132*k*cos(b)*sin(a),-.008+.174*k*sin(b)))
for j in range(37):
 b=-1.47+j*2.99/37;d=b+2.99/37
 for i in range(80):
  a=-pi+i*tau/80;e=a+tau/80
  mat='Visor' if abs((a+e)*.5)<1.34 and -.64<(b+d)*.5<.56 else ('Steel' if (b+d)*.5> .54 else 'Graphite')
  g.face([helmetpt(a,b),helmetpt(e,b),helmetpt(e,d),helmetpt(a,d)],mat)
for b in [-.65,.55]:
 sweep([helmetpt(-1.34+j*2.68/48,b,1.012) for j in range(49)],.0055,'Rubber')
for sign in [-1,1]:
 for r,aa,bb,m in [(.057,.124,.146,'Graphite'),(.049,.146,.155,'Steel'),(.040,.155,.160,'Amber'),(.034,.160,.164,'Graphite')]:
  tube((-.014,sign*aa,-.025),(-.014,sign*bb,-.025),r,m,40)
 sweep([helmetpt(sign*1.34,-.59+j*.055,1.015) for j in range(22)],.004,'Steel')
for i in range(7):
 a=(i-3)*.107;sweep([helmetpt(a,-.99+j*.05,1.016) for j in range(4)],.003,'Rubber',10)
save('Helmet')
# Preserve per-part pivots while arranging the source file into the sealed hero pose.
import gzip
from mathutils import Matrix, Euler
with gzip.open(root/'Source/Walker/Loader_motion.json.gz','rt') as stream:pose=json.load(stream)['820']
anchor=V(pose['Carriage'][:3]);anchor.z-=171.
mirror=Matrix.Diagonal(V((1,-1,1)))
def place(ob,row):
 ob.location=mirror @ ((V(row[:3])-anchor)*.01)
 frame=Euler(tuple(math.radians(x) for x in (-row[3],-row[4],row[5])),'XYZ').to_matrix()
 ob.rotation_euler=(mirror @ frame @ mirror).to_euler();ob.scale=row[6:]
def duplicate(source,name):
 child=source.copy();child.name=name;bpy.context.collection.objects.link(child);return child
for n,ob in parts.items():
 if n in pose:place(ob,pose[n])
for idx,side in enumerate(['Port','Starboard']):
 sign=-1 if not idx else 1
 for kind in ['Lamp','Gimbal']:
  ob=parts[kind] if not idx else duplicate(parts[kind],kind+side)
  row=list(pose['Lamp'+side])
  if kind=='Gimbal':row[3]=row[4]=0.
  place(ob,row);ob.name=kind+side
 for digit in range(5):
  parent=parts['Hand'+side]
  for j in range(3):
   ob=parts['Phalanx'+str(j)] if (idx==0 and digit==0) else duplicate(parts['Phalanx'+str(j)],side+str(digit)+str(j))
   ob.parent=parent
   x,y,z=((-sign*.05,-.14,-.09) if digit==4 else (-sign*.01,(-1.5+digit)*.074,-.194)) if j==0 else (0,0,-.108 if j==1 else -.092)
   ob.location=(x,-y,z)
   grip=.27 if idx else .21;bend=(8 if not j else 19)+(36 if not j else 54)*grip
   pitch=-sign*(37 if digit==4 and j==0 else bend);yaw=sign*46 if digit==4 and j==0 else 0
   ob.rotation_euler=(0,math.radians(-pitch),math.radians(-yaw))
   ob.scale=[(1.13 if digit==4 else 1.-.09*abs(digit-1)) if not j else 1.]*3;parent=ob
helmet=parts['Helmet'];helmet.parent=parts['Carriage'];helmet.location=(0,.065,1.07);helmet.rotation_euler[2]=math.pi/2
bpy.ops.object.select_all(action='DESELECT')
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':
  area.spaces.active.region_3d.view_distance=6.5
  area.spaces.active.region_3d.view_location=(0,0,1.82)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'EX47E_Modules.blend'),compress=True)
print('EX47E PARTS',len(parts))
