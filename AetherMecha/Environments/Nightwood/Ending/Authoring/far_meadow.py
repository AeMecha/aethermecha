"""Build low coastal grassland and flower drifts continuing out from the moon path."""
from pathlib import Path
import sys
import random
from math import sin, cos, exp, pi
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from geography import ROOT, strand
from littoral_ground import terrain_surface

rng = random.Random(46901)
vertices, faces, slots = [], [], []
from meadow_relief import slope

def put(x,y,z):
    vertices.append((x*.01,-y*.01,z*.01))
    return len(vertices)-1

def face(ids, slot):
    faces.append(ids[::-1])
    slots.append(slot)

# Width increases with distance from camera; the outer margin is off the moon lens.
def width(u): return 4900.+u*1.5
rings=[]
for j in range(202):
    u = 1900.+52100.*(j/201.)**1.36
    side=width(u)
    ring=[]
    for k in range(149):
        v=(k/74.-1.)*side
        p=slope(u,v);ring.append(put(*p))
    rings.append(ring)
for a,b in zip(rings,rings[1:]):
    for k in range(len(a)-1):
        face([a[k],b[k],b[k+1],a[k+1]],0)

# Model the blades that break the nearer skylines. The farthest drifts read
# as coherent patches in the turf material, below the lens's resolving power.
for patch in range(920):
    u0=rng.triangular(2900.,20500.,5350.)
    v0=rng.uniform(-.88,.88)*width(u0)
    for _ in range(rng.randint(8,26)):
        u=u0+rng.gauss(0,103); v=v0+rng.gauss(0,168)
        x,y,z=slope(u,v)
        if x<strand(y)+1300:continue
        for it in range(3):
            a=rng.random()*pi*2.;h=rng.uniform(25.,57.);r=rng.uniform(1.7,4.1)
            face([put(x-r*cos(a),y-r*sin(a),z-2),
                  put(x+r*cos(a),y+r*sin(a),z-2),
                  put(x+9*sin(a)+3,y-9*cos(a)+1,z+h)],1)
        if rng.random()<.17:
            a=rng.random()*pi*2.;h=rng.uniform(29,49);r=rng.uniform(3.5,6.2)
            l=[put(x+r*cos(a+i*pi/2),y+r*sin(a+i*pi/2),z+h) for i in range(4)]
            face(l,2)
name='SM_WindwardMeadow'
bpy.ops.wm.read_factory_settings(use_empty=True)
m=bpy.data.meshes.new(name);m.from_pydata(vertices,[],faces);m.update()
o=bpy.data.objects.new(name,m);bpy.context.collection.objects.link(o)
for key in ('Turf','Grass tips','Flower drifts'):m.materials.append(bpy.data.materials.new(key))
for poly,slot in zip(m.polygons,slots):
    poly.material_index=slot;poly.use_smooth=slot==0
o.select_set(True);bpy.context.view_layer.objects.active=o
bpy.ops.export_scene.fbx(filepath=str(ROOT/'Source'/(name+'.fbx')),use_selection=True,axis_forward='-Y',axis_up='Z',bake_anim=False,mesh_smooth_type='FACE')
