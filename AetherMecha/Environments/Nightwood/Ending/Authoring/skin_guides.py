"""Sample the exported wardrobe mesh, including skin influences and its actual UV seams."""
import bpy, json, numpy as np
from pathlib import Path
from math import sin,cos
from mathutils.bvhtree import BVHTree
from mathutils import Vector
root=Path(__file__).resolve().parents[1]/'Source'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=str(root/'SK_Lhaeira_MoonTide.fbx'),use_anim=False)
for obj in bpy.context.scene.objects:
 if obj.type!='MESH':continue
 ids={i for i,m in enumerate(obj.data.materials) if m.name.startswith('LH_Body')}
 if not ids:continue
 me=obj.data;me.calc_loop_triangles()
 triangles=[p for p in me.loop_triangles if p.material_index in ids]
 pts=[obj.matrix_world@v.co for v in me.vertices]
 if min(p.z for p in pts)>.08:continue
 idx=[list(t.vertices) for t in triangles];uv=np.array([[me.uv_layers.active.data[i].uv[:] for i in t.loops] for t in triangles])
 selected=sorted(set(i for t in idx for i in t))
 tree=BVHTree.FromPolygons(pts,idx,all_triangles=True)
 plantar=[]
 for i in selected:
  p=pts[i]
  if p.z<.081:plantar.append([[100*p.x,-100*p.y,100*p.z],{obj.vertex_groups[g.group].name:g.weight for g in me.vertices[i].groups if g.weight>.00001}])
 (root/'plantar_weights.json').write_text(json.dumps(plantar,separators=(',',':')))
 paths=[];widths=[]
 for side in (-1,1):
  def shin(z,a):
   ring=[pts[i] for i in selected if side*pts[i].x>0 and abs(pts[i].z-z)<.027]
   if not ring:ring=sorted((pts[i] for i in selected if side*pts[i].x>0),key=lambda p:abs(p.z-z))[:22]
   xc=(min(p.x for p in ring)+max(p.x for p in ring))*.5;yc=(min(p.y for p in ring)+max(p.y for p in ring))*.5
   n=Vector((side*sin(a),-cos(a),0));v=Vector((xc,yc,z))
   hit=tree.ray_cast(v+n*.31,-n,.41)[0]
   return tuple(hit or tree.find_nearest(v+n*.04)[0])
  def toe(x,y):
   hit=tree.ray_cast((side*x,y,.174),(0,0,-1),.168)[0]
   return tuple(hit or tree.find_nearest((side*x,y,.052))[0])
  for branch,(angle,phase) in enumerate([(.43,.85),(-1.07,3.2),(2.48,2.11)]):
   def theta(z):return angle+.39*sin(12*z+phase+side*.22)+.115*sin(49*z+phase)+.055*cos(85*z-phase)
   paths.append([shin(z,theta(z)) for z in np.linspace(.102,.872,255)]);widths.append(.0021 if branch==0 else .00165)
   for j,start in enumerate([.15,.32,.48,.65,.72]):
    paths.append([shin(start+.122*t,theta(start+.122*t)+((-1)**j)*.86*t**.8) for t in np.linspace(0,1,47)]);widths.append(.00115)
  start=np.array(shin(.104,.43+.39*sin(12*.104+.85+side*.22)+.115*sin(49*.104+.85)+.055*cos(85*.104-.85)))
  for j,x1 in enumerate([.0283,.0441,.056,.0675,.0772]):
   # A branching fan over the instep follows the extensor tendons to the toe roots.
   near=[p for i in selected if (p:=pts[i]).z<.08 and abs(side*p.x-x1)<.004]
   if not near:continue
   y1=min(p.y for p in near)+.006
   line=[]
   for t in np.linspace(0,1,110):
    x=(abs(start[0])*(1-t)+x1*t+.005*sin(t*7+side*.6)*sin(t*3.14))
    y=start[1]*(1-t)+y1*t
    line.append(toe(x,y))
   paths.append(line);widths.append(.0015 if j==1 else .00115)
 np.savez_compressed(root/'skin_paths.npz',p=np.array(pts),tri=np.array(idx),uv=uv,paths=np.concatenate(paths),widths=np.repeat(widths,[len(s) for s in paths]))
 print('SKIN_GUIDES',len(plantar),len(paths));break
