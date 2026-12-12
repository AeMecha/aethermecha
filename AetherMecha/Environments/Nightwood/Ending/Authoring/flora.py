"""Branching glass kelp, ciliated seed lanterns and an eroded headland with a walkable cap."""
import bpy,math,random,sys
from pathlib import Path
from mathutils import Vector
from math import sin,cos,pi
sys.path.insert(0,str(Path(__file__).parent))
from geography import ROOT,cliff_z
dst=ROOT/'Source'
bpy.ops.wm.read_factory_settings(use_empty=True)
def reset():
 global vertices,faces,slots
 vertices=[];faces=[];slots=[]
def vertex(p):
 x,y,z=p;vertices.append((x/100,-y/100,z/100));return len(vertices)-1
def polygon(f,slot):faces.append(tuple(reversed(f)));slots.append(slot)
def tube(points,radii,slot,n=7):
 loops=[]
 for j,pt in enumerate(points):
  v=Vector(pt);t=(Vector(points[min(j+1,len(points)-1)])-Vector(points[max(j-1,0)])).normalized()
  b=t.cross(Vector((0,0,1)) if abs(t.z)<.94 else Vector((0,1,0))).normalized();c=t.cross(b)
  loops.append([vertex(v+radii[j]*(b*cos(i*2*pi/n)+c*sin(i*2*pi/n))) for i in range(n)])
 for a,b in zip(loops,loops[1:]):
  for i in range(n):polygon((a[i],a[(i+1)%n],b[(i+1)%n],b[i]),slot)
def write(name,materials,smooth):
 mesh=bpy.data.meshes.new(name);mesh.from_pydata(vertices,[],faces);mesh.update()
 obj=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(obj)
 for m in materials:obj.data.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
 for p,k in zip(mesh.polygons,slots):p.material_index=k;p.use_smooth=smooth
 bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj
 bpy.ops.export_scene.fbx(filepath=str(dst/(name+'.fbx')),use_selection=True,object_types={'MESH'},axis_forward='-Y',axis_up='Z',bake_anim=False,mesh_smooth_type='FACE')
for variant in range(3):
 rng=random.Random(1607+variant*71);reset()
 for stalk in range(3+variant):
  phase=rng.random()*6.28;h=rng.uniform(44,132);reach=rng.uniform(17,47)
  def path(t):
   return Vector((reach*(cos(phase+.95*t)*t+.23*sin(t*3.1+phase)),reach*sin(phase+.95*t)*t,h*t-12))
  points=[path(j/16) for j in range(17)]
  tube(points,[1.25*(1-i/19)+.19 for i in range(17)],0)
  # Veined sail-like laminae branch from either side of the stem.
  for j in range(2,15):
   t=j/16;p=path(t);a=phase+j*2.39;arm=Vector((cos(a),sin(a),.45));wide=Vector((-sin(a),cos(a),.12))
   le=(sin(pi*t)**.8)*rng.uniform(14,28);midline=[];rows=[]
   for k in range(9):
    s=k/8;center=p+arm*le*s+Vector((0,0,le*(.40*sin(pi*s)-.14*s*s)));w=.19*le*sin(pi*s)**.72
    midline.append(center+.03*wide);rows.append([vertex(center+wide*w),vertex(center+Vector((0,0,w*.24))),vertex(center-wide*w)])
   for l,r in zip(rows,rows[1:]):
    polygon((l[0],r[0],r[1],l[1]),1);polygon((l[1],r[1],r[2],l[2]),1)
   tube(midline,[.31*(1-k/10)+.06 for k in range(9)],2,5)
  # Three curved filaments form a hollow lantern at each apex.
  p=path(1)
  for k in range(5):
   a=phase+k*2*pi/5
   tube([p+Vector((cos(a+1.4*s)*3.5*sin(s*pi),sin(a+1.4*s)*3.5*sin(pi*s),s*12)) for s in [j/12 for j in range(13)]],[.35]*13,2,5)
 write('SM_LanternKelp'+str(variant+1),['Stem','Membrane','Photophore'],True)
reset();rng=random.Random(458);rings=[];cx,cy=625,3100
for layer,(h,r) in enumerate([(-100,1.13),(26,1.12),(96,1.045),(148,1.08),(190,1.00),(257,.98),(310,1.002),(351,.968),(390,.993),(431,.942),(479,.95),(510,.926)]):
 row=[]
 for j in range(128):
  a=j*2*pi/128;n=1+.05*cos(5*a)+.024*sin(11*a+.4)+.014*cos(21*a)+.008*sin(44*a+layer*.24)
  x=cx+810*r*n*cos(a);y=cy+610*r*n*sin(a)
  z=cliff_z(x,y)+(h-510)*(1+.029*sin(7*a))+ (0 if layer==11 else 8*sin(5*a)+3*sin(17*a))
  row.append(vertex((x,y,z)))
 if rings:
  for j in range(128):polygon((rings[-1][j],rings[-1][(j+1)%128],row[(j+1)%128],row[j]),0)
 rings.append(row)
center=vertex((cx,cy,cliff_z(cx,cy)))
for j in range(128):polygon((row[j],row[(j+1)%128],center),0)
write('SM_IntertidalHeadland',['Basalt'],False)
