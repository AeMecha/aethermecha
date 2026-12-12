"""Three continuous, tapered liquid-metal feelers and their waterline collars."""
import bpy,math
from math import sin,cos,pi
from mathutils import Vector
from pathlib import Path
src=Path(__file__).resolve().parents[1]/'Source'
bpy.ops.wm.read_factory_settings(use_empty=True)
# These guide paths are in tunnel centimetres. Sequencer follows the same surface intersections.
import json
paths=[]
for strand in range(3):
    pts=[];radii=[]
    for j in range(65):
        v=j/64
        x=(4.0+strand)*sin(v*pi*1.72+strand*.57)*v+(9, -7, 5)[strand]*v*v
        y=(16,19,11)[strand]*v*v+(3,-6,4)[strand]*sin(2*pi*v)*v
        z=(71.,60.,50.)[strand]*v-(7.,3.,2.)[strand]*v**4
        # Beyond the waterline the tip curls through a second shallow bend.
        # The three profiles search different planes as the current moves them.
        tip=min(1.,max(0.,(v-.55)/.45));weight=tip*tip*(3-2*tip)
        x+=(11.,-9.,7.)[strand]*weight*sin(2.2*pi*tip+.55*strand)
        y+=(7.,5.,-4.)[strand]*weight*sin(1.36*pi*tip+.6)
        z-=3.6*weight
        # Wet tapered wire with slight, irregular necking and a small sensory droplet.
        r=(1.35-.99*v)*(1+.12*sin(v*16+strand)*sin(pi*v))+.31*math.exp(-((v-.944)/.031)**2)
        if v>.96:r*=max(.008,((1-v)/.04)**.57)
        pts.append(Vector((x,y,z)));radii.append(r)
    paths.append([list(v) for v in pts])
    pos=[];faces=[];uv=[]
    for j,p in enumerate(pts):
        axis=(pts[min(j+1,64)]-pts[max(j-1,0)]).normalized()
        u=(Vector((1,0,0))-axis*axis.x).normalized();v=axis.cross(u)
        for k in range(16):
            a=2*pi*k/16;q=p+radii[j]*(u*cos(a)+v*sin(a)*.90);pos.append((q.x*.01,-q.y*.01,q.z*.01))
        if j:
            for k in range(16):
                a=(j-1)*16+k;b=(j-1)*16+(k+1)%16;c=j*16+(k+1)%16;d=j*16+k
                faces.append((d,c,b,a));uv.append([(k/16,j/64),((k+1)/16,j/64),((k+1)/16,(j-1)/64),(k/16,(j-1)/64)])
    name='SM_SensoryWire'+str(strand+1);me=bpy.data.meshes.new(name);me.from_pydata(pos,[],faces);me.update();ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob)
    me.materials.append(bpy.data.materials.get('Quicksilver') or bpy.data.materials.new('Quicksilver'));layer=me.uv_layers.new(name='AlongFilament')
    for poly,coords in zip(me.polygons,uv):
        poly.use_smooth=True
        for l,coord in zip(poly.loop_indices,coords):layer.data[l].uv=coord
    bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
    bpy.ops.export_scene.fbx(filepath=str(src/(name+'.fbx')),use_selection=True,bake_anim=False,axis_forward='-Y',axis_up='Z',mesh_smooth_type='FACE')
(src/'SensoryPaths.json').write_text(json.dumps(paths,separators=(',',':')))
# Shallow annular crest catches the red light just around the breach.
verts=[];faces=[]
for r,z in ((.014,0.),(.029,.0026),(.042,.001),(.057,0.)):
    for k in range(48):verts.append((r*cos(2*pi*k/48),r*sin(2*pi*k/48),z))
for j in range(3):
    for k in range(48):faces.append((j*48+k,(j+1)*48+k,(j+1)*48+(k+1)%48,j*48+(k+1)%48))
name='SM_SumpMeniscus';me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update();o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o)
me.materials.append(bpy.data.materials.new('WaterRim'))
for poly in me.polygons:poly.use_smooth=True
me.uv_layers.new(name='Surface')
bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
bpy.ops.export_scene.fbx(filepath=str(src/(name+'.fbx')),use_selection=True,bake_anim=False,axis_forward='-Y',axis_up='Z',mesh_smooth_type='FACE')

