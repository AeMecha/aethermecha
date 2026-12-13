"""Build the compact service bay. Coordinates below are in set metres, +Y upstage."""
import bpy, bmesh, math
from mathutils import Vector
from pathlib import Path
from math import pi, sin, cos
from random import Random
root=Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
mesh=bmesh.new()
slots=['Slab','Patch','Rail','Black','Zinc','Pipe','Ochre','Rubber','Luminous','PilotRed','Glaze']
rng=Random(73)
def v(p):return Vector((p[0],-p[1],p[2]))
def finish(obj,mat,bevel):
    for f in obj['faces']:f.material_index=slots.index(mat)
    if bevel:
        ee=set(e for f in obj['faces'] for e in f.edges)
        bmesh.ops.bevel(mesh,geom=list(ee),offset=bevel,segments=2,affect='EDGES',clamp_overlap=True)
def box(center,size,mat,bevel=.012):
    new=bmesh.ops.create_cube(mesh,size=1)['verts']
    for a in new:a.co=v(tuple(q+s*k for q,s,k in zip(center,size,a.co)))
    faces=set(f for a in new for f in a.link_faces)
    bmesh.ops.reverse_faces(mesh,faces=list(faces))
    finish({'faces':faces},mat,min(bevel,min(size)*.18))
def tube(a,b,r,mat,n=16):
    aa,bb=v(a),v(b);direction=bb-aa
    quat=direction.to_track_quat('Z','Y')
    verts=bmesh.ops.create_cone(mesh,cap_ends=True,cap_tris=False,segments=n,radius1=r,radius2=r,depth=direction.length)['verts']
    for w in verts:w.co=quat@w.co+(aa+bb)/2
    for f in set(f for w in verts for f in w.link_faces):
        f.material_index=slots.index(mat);f.smooth=len(f.verts)==4
def pipe_mount(x,y,z):
    box((x,y+.25,z),(.18,.48,.10),'Black');box((x,y+.48,z),(.34,.06,.22),'Rail')
# Jointed in-situ slab under the carriage and service pit covers.
for x in range(-4,5):
    for y in range(-4,5):
        box((x*1.9,y*1.65,-.12),(1.893,1.644,.24),'Slab',.008)
for x in (-2.25,2.45):
    for i in range(12):
        y=-6+i*.88
        box((x,y,.009),(.30,.872,.022),'Rail')
        for k in range(9):box((x,y-.34+k*.084,.024),(.21,.037,.010),'Black',0)
# Deep wall joints, strata of conduit, two repair hatches and a numbered roller door.
for x in range(-4,5):
    for j in range(3):
        box((x*1.92,4.95,1.03+j*2.03),(1.903,.22,2.012),'Slab' if x!=2 or j!=0 else 'Patch',.017)
for x in (-6.,-3.55,-1.45,2.80,5.5):
    box((x,4.66,3.),(.18,.28,6.),'Rail')
    for z in (.4,2.45,4.6):box((x,4.48,z),(.285,.10,.34),'Black')
for x in (-3.35,4.28):
    box((x,4.55,1.66),(1.62,.24,3.32),'Black')
    for i in range(20):box((x,4.34,.19+.145*i),(1.49,.13,.12),'Rail')
    box((x,4.33,3.32),(1.85,.34,.21),'Rail');box((x,4.11,3.30),(.52,.035,.046),'Luminous')
for z,r,mat in [(3.80,.125,'Pipe'),(4.16,.15,'Rail'),(4.48,.064,'Zinc'),(1.22,.075,'Pipe')]:
    tube((-7.9,4.26,z),(7.9,4.26,z),r,mat,32)
    for x in (-7.2,-5.4,-3.2,-.6,1.6,3.9,6.1):
        tube((x-.035,4.26,z),(x+.035,4.26,z),r*1.28,'Zinc',28);pipe_mount(x,4.26,z)
for side in (-1,1):
    x=side*6.3
    box((x,.35,3.1),(.25,9.4,6.2),'Slab')
    for y in (-3.5,-.5,2.6):
        box((x-side*.18,y,3.1),(.23,.28,6.2),'Rail')
    for z in (1.2,1.60,3.8):
        tube((x-side*.32,-4.6,z),(x-side*.32,4.4,z),.108,'Pipe')
# Overhead gantry, eye, hoist line and a partially occluding service post.
for y in (-2.1,1.6,4.55):
    for z in (5.40,5.70):box((0,y,z),(12.8,.32,.07),'Rail')
    box((0,y,5.55),(12.8,.085,.31),'Black')
for x,y in [(-1.80,1.55),(-3.82,2.14),(3.2,3.35)]:
    for j in range(30):
        t=j/30;z=5.36-j*.126
        for k in range(12):
            pts=[]
            for a in (2*pi*k/12,2*pi*(k+1)/12):
                dx=.046*cos(a);pts.append((x+(dx if j%2 else 0),y+(0 if j%2 else dx),z+.085*sin(a)))
            tube(*pts,.009,'Rail',6)
# Catch the outer edges of the lens with an actual flange and hanging utility cable.
for x,y in [(-2.78,-2.70),(4.40,-1.30)]:
    tube((x,y,0),(x,y,5.22),.131,'Rail',36)
    for z in (.68,2.96,4.35):tube((x,y,z),(x,y,z+.082),.198,'Pipe',28)
    box((x,y,.08),(.46,.46,.16),'Black')
for i in range(3):
    last=None
    for j in range(31):
        t=j/30;p=(-5.+t*8.3,3.04+.18*i,5.61-1.03*sin(pi*t)+.105*i)
        if last:tube(last,p,.018+i*.004,'Rubber',10)
        last=p
# Slender wall sconces motivate the pools in the rear of the bay.
for x in (-5.1,-1.05,2.20):
    box((x,4.64,2.56),(.13,.17,1.37),'Black')
    box((x,4.53,2.56),(.047,.045,1.22),'Luminous')
for i in range(8):
    box((1.72+i*.095,4.53,.72),(.044,.07,.26),'Ochre')
# Recessed air exchange, louver cassettes and a service spine break up the high wall.
for x in (-4.9,-2.62,.60,3.50):
    box((x,4.57,3.61),(1.32,.29,1.08),'Black')
    for k in range(11):
        box((x,4.39,3.15+k*.086),(1.22,.14,.033),'Rail',.005)
    for dx in (-.65,.65):box((x+dx,4.36,3.59),(.062,.10,1.14),'Zinc')
for x in (-2.38,1.55):
    for oy in (0,.12):tube((x+oy,4.32,.13),(x+oy,4.32,3.64),.039,'Pipe')
    for z in (.67,1.64,2.92):box((x+.06,4.30,z),(.28,.11,.056),'Rail')
for y in (-2.6,-.4,1.8,3.55):
    box((-6.03,y,2.3),(.22,1.67,3.8),'Black')
    for k in range(15):box((-5.85,y,1.00+k*.19),(.19,1.54,.055),'Rail')
# Coat all faces with physically scaled planar coordinates; leave beveled radii intact.
mesh.normal_update()
uv=mesh.loops.layers.uv.new('UVMap')
for f in mesh.faces:
    axis=max(range(3),key=lambda i:abs(f.normal[i]));axes=[a for a in range(3) if a!=axis]
    for l in f.loops:l[uv].uv=tuple(l.vert.co[a]/1.6 for a in axes)
me=bpy.data.meshes.new('Fitted Bay');mesh.to_mesh(me);mesh.free()
ob=bpy.data.objects.new('SM_ServiceBay',me);bpy.context.collection.objects.link(ob)
for name in slots:me.materials.append(bpy.data.materials.new(name))
ob.select_set(True);bpy.context.view_layer.objects.active=ob
bpy.ops.export_scene.fbx(filepath=str(root/'SM_ServiceBay.fbx'),use_selection=True,bake_anim=False,axis_forward='-Y',axis_up='Z',mesh_smooth_type='FACE')
