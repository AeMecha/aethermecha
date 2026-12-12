"""Replace the forward cantilevers with centred, deck-mounted azimuth bearings."""
from pathlib import Path
import ast,bpy,bmesh,sys,math
from math import pi,cos,sin,tau
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
here=Path(__file__).resolve().parent;sys.path.insert(0,str(here))
from mount import *
base=here.parents[1];src=base/'Source/EX47E_ShoulderMounts';prior=here.parent/'EX47E_Industrial'
cab=bpy.data.objects['Carriage'];scene=bpy.context.scene
def library(path,names):
    tree=ast.parse(path.read_text());nodes=[n for n in tree.body if getattr(n,'name',None) in names]
    assert len(nodes)==len(names);exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),globals())
library(base.parent/'DreamsTunnel/Authoring/tunnel.py',{'Batch','tube'})
library(prior/'model.py',{'smooth_path','rail','sweep'})
library(prior/'castings.py',{'panel'})
library(prior/'machinery.py',{'lamp_mount','band'})
# Match nominal machining vertices from the earlier spec, not a spatial bounding box on the shell.
bm=bmesh.new();bm.from_mesh(cab.data)
from mathutils.kdtree import KDTree
for side,s in [('Port',-1),('Starboard',1)]:
    g=Batch();lamp_mount(s);old=KDTree(len(g.v))
    for i,(x,y,z) in enumerate(g.v):old.insert((x+s*.075,y,z),i)
    old.balance();matched={v for v in bm.verts if old.find(v.co)[2]<.000014}
    pick=[f for f in bm.faces if all(v in matched for v in f.verts)]
    assert len(pick)==len(g.faces),(side,len(pick),len(g.faces))
    bmesh.ops.delete(bm,geom=pick,context='FACES')
bm.to_mesh(cab.data);bm.free();cab.data.update()
surface=BVHTree.FromPolygons([v.co for v in cab.data.vertices],[list(f.vertices) for f in cab.data.polygons])
g=Batch()
def loop(x,y,r,n,z):
    points=[]
    for i in range(n):
        a=tau*i/n;dx=r*cos(a);dy=r*sin(a)
        roof=surface.ray_cast(V((x+dx,-(y+dy),1.72)),V((0,0,-1)),.4)[0]
        assert roof is not None,(dx,dy)
        points.append(V((x+dx,y+dy,z if z is not None else roof.z-.0008)))
    return points
for side in ('Port','Starboard'):
    x,y,z=pivot(side)
    # Broad foot machined to the slightly cambered shoulder; open bore receives the slewing spindle.
    shape=[(.133, None,'Graphite'),(.134,z-.251,'Steel'),(.124,z-.244,'Steel'),(.100,z-.244,'Graphite'),
           (.087,z-.233,'Graphite'),(.087,z-.2175,'Steel'),(.080,z-.212,'Steel'),(.034,z-.212,'Steel'),
           (.034,z-.245,'Graphite'),(.045,None,'Graphite')]
    rows=[loop(x,y,r,64,h) for r,h,mat in shape]
    for i,a in enumerate(rows):
        band(a,rows[(i+1)%len(rows)],shape[i][2])
    for i in range(4):
        a=pi/4+i*pi/2;xx=x+.112*cos(a);yy=y+.112*sin(a)
        tube((xx,yy,z-.2441),(xx,yy,z-.241),.0105,'Graphite',24)
        tube((xx,yy,z-.2411),(xx,yy,z-.236),.0081,'Chrome',6)
        tube((xx,yy,z-.2362),(xx,yy,z-.2358),.0033,'Graphite',6)
    # The supply enters from below the deck through the hollow pivot.
m=bpy.data.meshes.new('Turntable feet');m.from_pydata(g.v,[],g.faces);m.update()
for n in g.materials:m.materials.append(bpy.data.materials[n])
m.polygons.foreach_set('material_index',g.mi);uv=m.uv_layers.new(name=cab.data.uv_layers.active.name)
uv.data.foreach_set('uv',[x for v in g.uv for x in v])
bm=bmesh.new();bm.from_mesh(m);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000003)
for f in bm.faces:f.smooth=len(f.verts)==4 and abs(f.normal.z)<.97
for e in bm.edges:e.smooth=e.is_manifold and e.calc_face_angle(0.)<.55
bm.to_mesh(m);bm.free();add=bpy.data.objects.new('Deck feet',m);scene.collection.objects.link(add)
scene.frame_set(820);bpy.context.view_layer.update();add.matrix_world=cab.matrix_world.copy()
bpy.ops.object.select_all(action='DESELECT');add.select_set(True);cab.select_set(True);bpy.context.view_layer.objects.active=cab;bpy.ops.object.join()
def bl(p):return V((p[0],-p[1],p[2]))
for f in range(scene.frame_start,scene.frame_end+1):
    scene.frame_set(f);bpy.context.view_layer.update()
    for side in ('Port','Starboard'):
        origin=cab.matrix_world@bl(pivot(side))
        for n in ('Lamp','Gimbal'):
            o=bpy.data.objects[n+side];assert not o.parent;o.location=origin;o.keyframe_insert(data_path='location',frame=f)
scene.frame_set(853);bpy.context.view_layer.update()
temp=cab.copy();temp.animation_data_clear();temp.parent=None;temp.rotation_mode='XYZ';temp.location=(0,0,0);temp.rotation_euler=(0,0,0);temp.scale=(1,1,1)
scene.collection.objects.link(temp);bpy.ops.object.select_all(action='DESELECT');temp.select_set(True);bpy.context.view_layer.objects.active=temp
bpy.ops.export_scene.fbx(filepath=str(src/'SM_EX47E_Carriage.fbx'),use_selection=True,object_types={'MESH'},bake_anim=False,axis_forward='-Y',axis_up='Z',mesh_smooth_type='FACE')
bpy.data.objects.remove(temp,do_unlink=True)
# Extend the two rails from the same fixed mounting points on the starboard console.
out=src
library(here.parent/'EX47E_Survey/assembly.py',{'Surface','bl','rings','circ','line','shell','cyl','export'})
g=Surface()
old=(.301,-.675,.885)
def rebase(point):return tuple(point[i]+old[i]-PROJECTOR[i] for i in range(3))
line([rebase((.204,.055,-.041)),rebase((.171,.053,-.044)),(.173,.042,-.057),(.065,.007,-.036),(0,0,-.020)],.018,'Steel',12)
line([rebase((.205,.056,-.110)),rebase((.158,.055,-.104)),(.156,.036,-.087),(.058,.006,-.055),(0,0,-.034)],.009,'Graphite')
shell([(.054,-.046),(.080,-.028),(.076,-.005),(.067,.001),(.053,-.008)],'Graphite',8)
shell([(.067,-.012),(.075,-.009),(.071,-.002),(.060,-.002)],'Steel',24)
cyl((0,0,-.006),(0,0,-.004),.054,'SurveyLens',36)
for a in (0,2.1,4.2):cyl((.065*cos(a),.065*sin(a),-.006),(.065*cos(a),.065*sin(a),.0004),.003,'Chrome',8)
emitter=bpy.data.objects['RouteProjector'];replacement=g.build('RouteProjector',.0008)
emitter.data=replacement.data;bpy.data.objects.remove(replacement,do_unlink=True)
emitter.location=bl(PROJECTOR)
for layer,(rgb,alpha) in GLASS.items():
    m=bpy.data.materials[layer];m.diffuse_color=(*rgb,alpha)
    shader=m.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value=(*rgb,1);shader.inputs['Alpha'].default_value=alpha
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(src/'EX47E_ShoulderMounts.blend'),compress=True)
print('SHOULDERS',pivot('Port'),pivot('Starboard'),'mounted and registered')
