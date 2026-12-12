"""EX-47E castings in the Lantern rig's local hard-point coordinate systems (metres)."""
import sys,math,bmesh,bpy,json,os
from math import sin,cos,pi,tau
from pathlib import Path
from mathutils import Vector as V
here=Path(__file__).resolve().parent;sys.path.insert(0,str(here.parent))
from walker_hatch import PIVOT,lower_pin,upper_pin
root=here.parents[1];out=root/'Source/EX47E_Refined';PASS=int(os.getenv('EX47_PASS','5'))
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
 for f in bm.faces:
  material=g.materials[f.material_index]
  f.smooth=PASS<5 or material not in ('Porcelain','Stripe','Warning','Badge','Display','Fabric') and (material in ('Chrome','Coolant','Sleeve','Windshield','Visor','LampGlass') or f.calc_area()<.024)
 for e in bm.edges:e.smooth=e.is_manifold and e.calc_face_angle(0.)<.55
 bm.to_mesh(m);bm.free();m.update()
 obj=bpy.data.objects.new(name,m);bpy.context.collection.objects.link(obj)
 bevel=obj.modifiers.new('Tool radius','BEVEL');bevel.width=.0035;bevel.segments=3;bevel.limit_method='ANGLE';bevel.angle_limit=.55;bevel.harden_normals=True
 if PASS>=5 and 'Steel' in g.materials:bevel.material=g.materials.index('Steel')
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
 ps=smooth_path(pts,15);sweep(ps,r*.91,'Coolant',32);sweep(ps,r,'Sleeve',36)
 traveled=0.;next_ring=spacing
 for i in range(1,len(ps)):
  axis=(ps[i]-ps[i-1]).normalized();traveled+=(ps[i]-ps[i-1]).length
  if traveled>=next_ring:
   c=ps[i];tube(c-axis*.005,c+axis*.005,r*1.058,'Steel',32);next_ring+=spacing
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
exec(compile((here/'castings.py').read_text(),str(here/'castings.py'),'exec'))
# Low armoured tub, raised seat, full footwell and a compact rear thermal cassette.
casting([(-.232,0,-.001,.275,.407),(-.20,0,-.095,.41,.52),(-.154,0,-.09,.486,.63)],'Graphite')
casting([(-.148,0,.12,.37,.22),(.08,0,.13,.40,.245),(.25,0,.13,.31,.196)],'Graphite')
# The cockpit back is a contoured pressure tub. Its rim does not extend into the actuator corridor.
for j in range(28):
 a=math.radians(-101+j*202/28);b=math.radians(-101+(j+1)*202/28)
 def tubpt(t,z,w,d):return V((w*sin(t),.075+d*cos(t),z))
 profiles=[(.16,.412,.308),(.30,.532,.405),(.91,.565,.410),(1.38,.538,.355),(1.55,.425,.288)]
 for (z,w,d),(zz,ww,dd) in zip(profiles,profiles[1:]):
  v=[tubpt(a,z,w,d),tubpt(b,z,w,d),tubpt(b,zz,ww,dd),tubpt(a,zz,ww,dd)]
  g.face(v,'Graphite');g.face(v[::-1],'Graphite')
for sign in [-1,1]:
 rail([(sign*.33,.21,.10),(sign*.485,.11,.27),(sign*.525,-.045,.81),(sign*.518,-.015,1.29),(sign*.386,.12,1.52)],.045,'Steel')
 if PASS>=3:
  rail([(sign*.335,-.11,.19),(sign*.470,-.164,.36),(sign*.515,-.134,.78),(sign*.517,-.133,1.19),(sign*.459,-.112,1.39),(sign*.326,-.064,1.53),(sign*.07,-.048,1.563)],.019,'Amber')
  for j in range(3):
   t=.495+j*.23
   box((sign*.519,-.137,t),(.059,.042,.023),'Graphite')
pelvis()
casting([(.26,0,-.11,.26,.29),(.32,0,-.09,.318,.31),(.38,0,-.09,.29,.30)],'Fabric')
casting([(.35,0,.125,.25,.105),(.51,0,.14,.32,.12),(1.07,0,.16,.32,.10),(1.23,0,.16,.24,.10)],'Fabric')
plate(0,.052,1.19,.257,.136,'Rubber');box((0,.15,1.19),(.145,.07,.18),'Steel')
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
 shoulder(s)
 if PASS>=3:
  rail([(s*.91,-.30,1.497),(s*1.028,-.239,1.457),(s*1.085,-.128,1.431),(s*1.06,.049,1.398)],.021,'Rubber')
  for t in [1.173,1.269,1.382]:
   tube((s*.605,.37,t),(s*.638,.421,t+.033),.031,'Graphite',20)
 tube((s*.932,-.31,1.439),(s*.932,-.31,1.54),.105,'Graphite',36)
 tube((s*.932,-.31,1.477),(s*.932,-.31,1.54),.121,'Steel',32)
 rail([(s*.932,-.31,1.477),(s*.932,-.17,1.43),(s*.935,.06,1.48)],.075,'Steel')
 roof_start=len(g.v)
 # Fixed roof lights are separate from the two steerable shoulder optics.
 rail([(s*.43,.07,1.54),(s*.41,-.005,1.77),(s*.32,-.175,1.85)],.052,'Steel')
 plate(s*.31,-.236,1.842,.434,.157,'Graphite',depth=.153)
 plate(s*.31,-.251,1.842,.386,.115,'Steel')
 plate(s*.31,-.26,1.842,.330,.075,'LampGlass')
 for j in [-1,1]:bolt((s*.31+j*.195,-.257,1.842),r=.010)
 # Recess the light cassette behind the arc swept by the fully-open windshield.
 for i in range(roof_start,len(g.v)):
  x,y,z=g.v[i];g.v[i]=(x,y-.142,z)
 # Powered feed to pelvis and rear heat exchanger jacket.
 fluid([(s*.40,.57,1.12),(s*.59,.51,.97),(s*.683,.11,.84),(s*.68,-.14,.52),(s*.53,-.40,.32)],.049)
 fluid([(s*.51,-.39,.34),(s*.55,-.62,.13),(s*.44,-.772,-.101),(s*.30,-.785,-.158),(s*.142,-.762,-.15)],.043)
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
if PASS>=5:roof_and_rear()
save('Carriage')
# New bumper and castellated access lid. Small hazard emblem on the lower front.
casting([(-.192,0,-.535,.232,.146),(-.10,0,-.589,.312,.178),(.096,0,-.62,.385,.152),(.187,0,-.60,.335,.109)],'Graphite')
front([(-.317,.106),(-.262,.144),(.262,.144),(.317,.106),(.240,-.114),(.174,-.17),(-.174,-.17),(-.240,-.114)],-.795,.043,'Porcelain')
faceplate(0,-.797,-.014,.154,.132,'Warning')
for k in [-1,1]:
 for x,z in [(.252,.085),(.183,-.119)]:bolt((k*x,-.798,z),r=.014)
save('ShinGuard')
# Wide curved windscreen with rounded corners, rubber double seal and an external sill.
def pane(x,t):
 # Elliptical corner fillets on a tapered perimeter, with a deeper central bow.
 base=.579-.131*t
 d=min(1.,t/.20) if t<.45 else min(1.,(1.-t)/.20)
 w=base-.224*(1.-math.sqrt(max(0.,1.-(1.-d)**2)))
 y=-.039-.462*t-.12*sin(pi*t)-.186*(1-x*x)
 return V((x*w,y, .060-1.565*t+.052*x*x*t))
for j in range(28):
 for i in range(38):
  x=i/19-1;t=j/28
  g.face([pane(x,t),pane(x+1/19,t),pane(x+1/19,t+1/28),pane(x,t+1/28)],'Windshield')
for s in [-1,1]:
 edge=[pane(s,j/44) for j in range(45)]
 sweep(edge,.048,'Graphite',28)
 sweep([p+V((s*.009,-.019,0)) for p in edge],.026,'Chrome',24)
 for top,end in ([(.08,.23),(.245,.50),(.515,.745),(.76,.91)] if PASS>=3 else [( .12,.38),(.6,.86)]):
  sweep([pane(s,top+(end-top)*j/19)+V((-s*.025,-.041,0)) for j in range(20)],.011,'Amber',10)
 up=V(upper_pin(s));match=pane(s,(.06-up.z)/1.565)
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
if PASS>=3:
 for sign in [-1,1]:
  p=pane(sign*.86,1.0)
  panel([(p.x+sign*x,p.y+dy,p.z+z) for x,dy,z in [(-.045,-.041,.034),(.052,-.043,.049),(.080,-.047,-.010),(.030,-.055,-.064),(-.044,-.044,-.046)]],(0,-1,0),.019,'Steel')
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
if PASS>=5:
 rail([(-.119,.008,-.133),(-.166,.091,-.096),(-.142,.158,-.049),(-.081,.171,.001)],.014,'Rubber')
 tube((-.085,.168,-.015),(-.082,.171,.014),.023,'Chrome',20)
save('Gimbal')
# Limb armor is kept clear of the coupling, with staggered edges and structural members under it.
for s,side in [(-1,'Port'),(1,'Starboard')]:
 for part,w,d in [('Thigh',.263,.252),('Shin',.241,.235),('UpperArm',.189,.195),('Gauntlet',.225,.205)]:
  limb(part,s,w,d)
  if PASS>=5:
   if part in ('Thigh','Shin'):final_leg(part,s,w,d)
   else:final_arm(part,s,w,d)
  save(part+side)
 # Low segmented load-bearing foot; preserve original sole height and roll points.
 casting([(-.135,0,-.118,.305,.441),(-.105,0,-.141,.395,.486),(-.041,0,-.121,.393,.464),(.040,0,-.082,.30,.393)],'Rubber')
 casting([(-.055,0,-.086,.283,.349),(.026,0,-.095,.338,.374),(.105,0,-.034,.257,.297),(.177,0,.009,.171,.191)],'Steel')
 for j in (-1,0,1):
  casting([(-.091,j*.204,-.429,.095,.173),(-.052,j*.203,-.45,.098,.179),(.027,j*.203,-.44,.098,.165),(.084,j*.192,-.36,.089,.126)],'Porcelain')
  bolt((j*.203,-.572,-.014),r=.011)
 for j in range(6):
  box((s*.361,-.46+j*.146,-.068),(.080,.074,.083),'Graphite')
 joint((0,.065,.142),.113,.44)
 if PASS>=2:
  # Floating instep shield wraps the talus without bridging the ankle hinge.
  panel([(-.285,-.219,.046),(-.209,-.32,.115),(.181,-.32,.115),(.282,-.244,.067),(.208,-.127,.178),(-.158,-.113,.188)],(0,-.55,.83),.031,'Porcelain',[(.19,-.237,.116),(-.183,-.236,.116)])
  for xx in [-.22,0,.22]:
   panel([(xx-.075,-.581,.023),(xx-.068,-.630,-.036),(xx+.057,-.630,-.036),(xx+.079,-.576,.019)],(0,-.68,.72),.019,'Steel')
  for k in [-1,1]:
   sleeve((k*.241,-.19,.059),(k*.202,.028,.143),.036)

 if PASS>=5:
  for k in [-1,1]:
   # Cast instep wings arch over the ankle, clear of the rolling toe.
   panel([(k*x,y,z) for x,y,z in [(.061,-.431,.062),(.191,-.425,.062),(.286,-.320,.088),(.229,-.102,.212),(.108,-.112,.244),(.061,-.247,.160)]],(k*.30,-.51,.81),.032,'Porcelain')
   bolt((k*.186,-.247,.161),(k*.30,-.51,.81),.013)
   sleeve((k*.267,.091,.104),(k*.224,.181,.011),.038,'Steel')
  plate(0,-.601,-.054,.556,.043,'Graphite')
 save('Foot'+side)
 # Replaceable wrist palm with four independent finger chains and an opposed thumb.
 casting([(-.218,0,0,.099,.154),(-.161,s*.007,.015,.12,.16),(-.066,0,.009,.121,.146),(.025,0,0,.077,.10)],'Graphite')
 casting([(-.161,s*.092,.01,.038,.12),(-.099,s*.098,.014,.042,.13),(-.037,s*.088,.016,.039,.098)],'Porcelain')
 joint((0,0,.005),.09,.177)
 if PASS>=2:
  for z,dx in [(-.054,.115),(-.107,.124),(-.162,.106)]:
   panel([(s*dx,yy,zz) for yy,zz in [(-.108,z+.026),(.077,z+.026),(.120,z),(.082,z-.023),(-.106,z-.019)]],(s,0,0),.025,'Porcelain')
  for k in range(4):
   y=(k-1.5)*.073
   sleeve((s*.070,y,-.055),(s*.082,y,-.183),.017,'Steel')
   tube((-s*.048,y,-.192),(s*.065,y,-.192),.044,'Graphite',28)

 save('Hand'+side)
# Phalanges point along minus Z, with per-digit pivots supplied by the assembly actor.
for index,(length,r) in enumerate([(.108,.038),(.092,.032),(.073,.028)]):
 joint((0,0,0),r*1.12,r*1.69)
 casting([(-length+.008,0,0,r*.62,r*.66),(-length*.54,0,.002,r*.88,r*.84),(-.018,0,0,r,r*.88)],'Steel')
 box((0,-r*.64,-length*.54),(r*1.27,.018,length*.54),'Rubber')
 if index<2:
  cowl([(-.012,r*1.06,r*1.04,119,240,0),(-length*.30,r*1.17,r*1.08,105,250,0),(-length*.73,r*.87,r*.92,131,231,0)],'Porcelain',.008,5)
  for sx in [-1,1]:bolt((sx*r*.76,.002,-.013),(sx,0,0),.006)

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
with gzip.open(out/'Articulation.json.gz','rt') as stream:pose=json.load(stream)['820']
anchor=V(pose['Carriage'][:3]);anchor.z-=215.5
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
bpy.ops.wm.save_as_mainfile(filepath=str(out/'EX47E_Refined.blend'),compress=True)
print('EX47E PARTS',len(parts))
