"""Model three wind-weighted luminous meadow species and the moonward rolling turf."""
from pathlib import Path
from math import cos, sin, tau, pi
import sys, random
import bpy
from mathutils import Vector
sys.path.insert(0, str(Path(__file__).resolve().parent))
from geography import ROOT, strand
from meadow_relief import ground_point, slope, outer_ground

rng = random.Random(3769)
bpy.ops.wm.read_factory_settings(use_empty=True)
verts, faces, slots, colors = [], [], [], []
def point(x,y,z,weight=0,hue=.5,light=0):
    verts.append((x*.01,-y*.01,z*.01))
    colors.append((max(0.,min(1.,weight)),hue,light,1))
    return len(verts)-1

def face(slot,ids):
    faces.append(tuple(reversed(ids))); slots.append(slot)

def export(name,materials):
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update()
    obj=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(obj)
    for name_ in materials:mesh.materials.append(bpy.data.materials.new(name_))
    for p,i in zip(mesh.polygons,slots):p.material_index=i;p.use_smooth=True
    c=mesh.color_attributes.new(name='Breeze and bioluminescence',type='FLOAT_COLOR',domain='POINT')
    c.data.foreach_set('color',[k for v in colors for k in v]);mesh.color_attributes.active_color=c
    bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj
    bpy.ops.export_scene.fbx(filepath=str(ROOT/'Source'/(name+'.fbx')),use_selection=True,axis_forward='-Y',axis_up='Z',colors_type='LINEAR',bake_anim=False,mesh_smooth_type='FACE')
    print('MEADOW_MESH',name,len(verts),len(faces),flush=True)
    verts.clear();faces.clear();slots.clear();colors.clear()

def make_plant(x,y,z,scale,angle,hue,species):
    ca,sa=cos(angle),sin(angle)
    def v(pt,light):
        a,b,h=pt
        return point(x+(ca*a-sa*b)*scale,y+(sa*a+ca*b)*scale,z+h*scale,min(1.,max(0.,h*scale/95))**1.55,hue,light)
    def tube(path,radii,slot,lights,sides=5):
        rings=[]
        for i,p in enumerate(path):
            axis=(Vector(path[min(len(path)-1,i+1)])-Vector(path[max(0,i-1)])).normalized()
            cross=axis.cross(Vector((0,1,0))).normalized()
            side=axis.cross(cross)
            rings.append([v(Vector(p)+radii[i]*(cross*cos(j*tau/sides)+side*sin(j*tau/sides)),lights[i]) for j in range(sides)])
        for a,b in zip(rings,rings[1:]):
            for j in range(sides):face(slot,(a[j],a[(j+1)%sides],b[(j+1)%sides],b[j]))
    def sail(a,profile,slot):
        rings=[]
        for r,h,w,bend,mid,edge in profile:
            an=a+bend
            rings.append([v((r*cos(an)-k*w*sin(an),r*sin(an)+k*w*cos(an),h+(1-abs(k))*w*.36),mid if k==0 else edge) for k in (-1,0,1)])
        for lo,hi in zip(rings,rings[1:]):
            for k in (0,1):face(slot,(lo[k],lo[k+1],hi[k+1],hi[k]))
    for j in range(3):
        a=j*tau/3+.35
        sail(a,[(0,0,.3,0,.08,.03),(7,12,2.5,.1,.52,.08),(18,19,3.5,.35,.72,.12),(26,16,.1,.58,.87,.15)],0)
    if species==0: # An open, three-ribbed lantern enclosing a luminous seed.
        tube([(0,0,0),(-4,1,19),(0,0,38)],(1.7,1.45,1.2),0,(.08,.25,.54))
        for j in range(3):
            a=j*tau/3
            sail(a,[(0,37,1.4,0,.30,.28),(8,42,4.1,.12,.35,.78),(11,52,4.8,.31,.25,.98),(6,59,3,.57,.25,1),(2,64,.35,.68,.92,1)],1)
        tube([(0,0,38),(0,0,45),(0,0,48),(0,0,54),(0,0,57)],(.6,1.5,3.4,2.5,.12),2,(.35,.72,.97,1,.97),7)
    elif species==1: # Paired rolled fronds with bead-like sori on the curled tips.
        for sign,top in ((1,46),(-1,34)):
            path=[(0,0,0),(sign*3,0,top*.43),(sign*7,0,top*.76)]
            for j in range(12):
                a=pi-j*.45;r=9.-j*.53
                path.append((sign*(14.+r*cos(a)),j*.28,top+r*sin(a)))
            tube(path,[1.5,1.4,1.2]+[1.15-j*.052 for j in range(12)],1,[.11,.16,.21]+[.52+.4*sin(j*.19) for j in range(12)])
            for j in (4,6,8,10):
                a,b,h=path[j]
                tube([(a,b,h),(a,b-.5,h+1.6),(a,b,h+3)],(.63,1.32,.15),2,(.61,.90,.71))
    else: # Low star of swept translucent blades, with raised luminous ribs.
        for j in range(7):
            a=j*tau/7
            sail(a,[(0,3,.4,0,.14,.05),(7,10,3.2,.16,.68,.23),(16,20,3.9,.42,.82,.33),(22,29,.2,.74,.99,.66)],1)
        tube([(0,0,4),(0,0,14),(0,0,21)],(1.2,3.1,.25),2,(.2,.9,.98),6)

# Near beds flank the walking lane. Looser colonies take over on the folds beyond it.
for group in range(148):
    if group<45:
        u0=rng.uniform(40,2800);v0=rng.choice((-1,1))*rng.uniform(140,540)
    elif group<107:
        u0=rng.uniform(250,6800);v0=rng.uniform(-2000,2000)
    else:
        u0=rng.uniform(3500,16000);v0=rng.uniform(-.53,.53)*u0
    typ=group%3; phase=rng.random(); hue=(.14,.48,.79)[typ]
    for i in range(rng.randint(3,8)):
        u=u0+rng.gauss(0,56+u0*.009);w=v0+rng.gauss(0,31+u0*.012)
        if u<0 or abs(w)<100:continue
        x,y,land=ground_point(u,w)
        if x<strand(y)+190:continue
        z=max(land,slope(u,w)[2])
        make_plant(x,y,z-2.8,rng.uniform(.69,1.28)*(1+min(.45,u/20000)),phase*tau+i*.91,
                   min(.98,max(.02,hue+rng.uniform(-.11,.11))),typ)
export('SM_MoonwardFlora',('Veined blades','Lantern sepals and fronds','Seeds'))

# The new outer surface starts under the old turf, then carries its relief past 1.4 km.
rings=[]
for i in range(91):
    u=49200.+101800.*i/90;w=4900.+u*1.5
    rings.append([point(*outer_ground(u,(j/55.-1)*w)) for j in range(111)])
for a,b in zip(rings,rings[1:]):
    for j in range(len(a)-1):face(0,(a[j],b[j],b[j+1],a[j+1]))
export('SM_MoonwardPastures',('Far turf',))

# Irregular beds of thousands of small blooms coalesce into swaths at distance.
# At grazing angles a few ascending, wind-bent stems give each bed a broken edge.
for group in range(485):
    u0=rng.triangular(2800,145000,15000)
    if group<150:u0=rng.uniform(2600,17300)
    v0=rng.uniform(-.68,.68)*u0
    aspect=rng.uniform(1.3,3.7);span=rng.uniform(45,166)+u0*.006
    hue=rng.uniform(.05,.97);angle=rng.uniform(-.38,.38)
    for i in range(rng.randint(17,38)):
        du=rng.gauss(0,span*.42);dw=rng.gauss(0,span*aspect*.38);u=u0+du+dw*angle;w=v0+dw
        x,y,z=outer_ground(u,w) if u>53000 else slope(u,w)
        if x<strand(y)+1200:continue
        # These are flower colonies, with distant individual crowns merging to one meshlet.
        size=rng.uniform(4.5,12.)+u*.00084;h=rng.uniform(28,48)+u*.00032
        vtx=[]
        for j in range(5):
            a=j*tau/5;vtx.append(point(x+size*cos(a),y+size*sin(a),z+h+size*.27*sin(2*a),.45,hue,.22))
        tip=point(x+1,y+2,z+h+size*.8,.68,hue,.92)
        for j in range(5):face(0,(vtx[j],vtx[(j+1)%5],tip))
export('SM_MoonwardColonies',('Distant corollas',))
