"""Rooted luminous lance leaves and nodding meadow cups, in the coastal set's coordinates."""
from pathlib import Path
import math
import random
import sys
import bpy
sys.path.insert(0, str(Path(__file__).parent))
from geography import ROOT
from littoral_ground import terrain_surface
from math import cos, sin, tau

rng = random.Random(74191)
bpy.ops.wm.read_factory_settings(use_empty=True)
vertices, colors, faces, slots = [], [], [], []
def vertex(x, y, z, h, hue, light):
    vertices.append((x / 100, -y / 100, z / 100))
    colors.append((min(1., max(0., h / 60)), hue, light, 1.))
    return len(vertices)-1

def polygon(slot, indices):
    faces.append(indices[::-1])
    slots.append(slot)

def rosette(x, y, z, scale, angle, hue, flowering):
    # A raised midrib catches light across each folded leaf.
    for j in range(6):
        a=angle+j*tau/6+rng.uniform(-.23,.23)
        reach=scale*rng.uniform(12,20)
        tall=scale*rng.uniform(22,35)
        c,s=cos(a),sin(a)
        rings=[]
        for f,width in [(0,.28),(.42,3.1),(.72,2.1),(1,.05)]:
            h=tall*(f+.26*sin(math.pi*f))
            rings.append([vertex(x+c*reach*f*f-s*w*scale*width,y+s*reach*f*f+c*w*scale*width,
                z+h+(1.-abs(w))*1.65*scale*sin(math.pi*f),h,hue,
                (.075+.83*(1-abs(w)))*(.32+.68*f)) for w in (-1,0,1)])
        for lower,upper in zip(rings,rings[1:]):
            for k in (0,1):polygon(0,[lower[k],lower[k+1],upper[k+1],upper[k]])
    if not flowering:return
    height=scale*rng.uniform(42,58)
    lean=scale*rng.uniform(4,10)
    c,s=cos(angle),sin(angle)
    stalk=[]
    for f in (0,.45,.78,1):
        stalk.append([vertex(x+c*lean*f*f+.54*cos(a),y+s*lean*f*f+.54*sin(a),
            z+height*f,height*f,hue,.11) for a in (0,tau/3,2*tau/3)])
    for lower,upper in zip(stalk,stalk[1:]):
        for i in range(3):polygon(0,[lower[i],lower[(i+1)%3],upper[(i+1)%3],upper[i]])
    for k in range(6):
        a=angle+k*tau/6
        radius=scale*rng.uniform(4.2,6.3); c1,s1=cos(a),sin(a)
        tiers=[]
        for reach,wid,h,glow in [(0,.11,0,.89),(.43,.38,.45,.55),(.80,.46,.84,.26),(1.12,.11,.77,.72)]:
            tiers.append([vertex(x+c*lean+radius*(c1*reach-s1*l*wid),
                y+s*lean+radius*(s1*reach+c1*l*wid),z+height+radius*(h+.21*abs(l)*wid),
                height,hue,glow*(.68+.32*abs(l))) for l in (-1,0,1)])
        for lo,hi in zip(tiers,tiers[1:]):
            for i in (0,1):polygon(1,[lo[i],lo[i+1],hi[i+1],hi[i]])
    r=1.15*scale
    ring=[vertex(x+c*lean+r*cos(a),y+s*lean+r*sin(a),z+height+1.6*scale,height,hue,1) for a in [j*tau/6 for j in range(6)]]
    tip=vertex(x+c*lean,y+s*lean,z+height+3.2*scale,height,hue,1)
    for i in range(6):polygon(2,[ring[i],ring[(i+1)%6],tip])

for patch in range(186):
    along=rng.uniform(20,4400)
    cross=rng.choice((-1,1))*rng.uniform(44,1450)
    if patch<52:
        along=rng.uniform(170,2350)
        cross=rng.choice((-1,1))*rng.uniform(67,390)
    group_hue=rng.random()
    for _ in range(rng.randint(4,10)):
        u=along+rng.gauss(0,42);w=cross+rng.gauss(0,29)
        if abs(w)<38:continue
        x=435+.891*u-.454*w;y=4275+.454*u+.891*w
        rosette(x,y,terrain_surface(x,y)-1.4,rng.uniform(.53,1.13),rng.uniform(0,tau),group_hue,rng.random()<.62)
name='SM_MeadowNightBlooms'
mesh=bpy.data.meshes.new(name);mesh.from_pydata(vertices,[],faces);mesh.update()
obj=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(obj)
for material in ('Leaves','Violet cups','Anthers'):mesh.materials.append(bpy.data.materials.new(material))
for f,i in zip(mesh.polygons,slots):f.material_index=i;f.use_smooth=True
attr=mesh.color_attributes.new(name='Wind and veins',type='FLOAT_COLOR',domain='POINT')
attr.data.foreach_set('color',[k for col in colors for k in col]);mesh.color_attributes.active_color=attr
obj.select_set(True);bpy.context.view_layer.objects.active=obj
bpy.ops.export_scene.fbx(filepath=str(ROOT/'Source'/(name+'.fbx')),use_selection=True,axis_forward='-Y',axis_up='Z',colors_type='LINEAR',bake_anim=False,mesh_smooth_type='FACE')
