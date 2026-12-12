"""A shallow, irregular layer of curled leaves at the contact plane of the clearing."""
import bpy,math,random
from pathlib import Path
from math import sin,cos,pi
root=Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
v=[];tr=[];colors=[];rng=random.Random(4817)
for leaf in range(310):
    a=rng.random()*2*pi
    radius=rng.random()**.7
    x=cos(a)*radius*.9;y=sin(a)*radius*.7
    angle=rng.random()*2*pi;length=rng.uniform(.023,.065);width=length*rng.uniform(.22,.34)
    curl=rng.uniform(.002,.008);lift=rng.uniform(.0005,.0035);twist=rng.uniform(-.28,.28)
    slot=rng.choices(range(3),weights=[5,3,1])[0]
    ids=[]
    for j in range(7):
        t=j/6
        across=width*(.007+sin(pi*t)**.84)*(1-.15*t)
        row=[]
        for side in (-1,0,1):
            s=(t-.5)*length;w=across*side
            row.append(len(v))
            v.append((x+s*cos(angle)-w*sin(angle),y+s*sin(angle)+w*cos(angle),lift+curl*t*t+abs(side)*curl*.32*sin(pi*t)+side*twist*w*t))
        ids.append(row)
    for j in range(6):
        for k in range(2):
            tr.append((ids[j][k],ids[j+1][k],ids[j+1][k+1],ids[j][k+1]));colors.append(slot)
m=bpy.data.meshes.new('Underfoot');m.from_pydata(v,[],tr);m.update()
o=bpy.data.objects.new('SM_GladeDryLeaves',m);bpy.context.collection.objects.link(o)
for name in ('Peat','Beech','Russet'):m.materials.append(bpy.data.materials.new(name))
for p,c in zip(m.polygons,colors):p.material_index=c;p.use_smooth=True
bpy.ops.export_scene.fbx(filepath=str(root/'Source/SM_GladeDryLeaves.fbx'),axis_forward='Y',axis_up='Z',add_leaf_bones=False)
