"""Fabricate the Ruby pump-runner in Blender. Local +Y is forward in the UE shot."""
from pathlib import Path
import bpy,math,random
from mathutils import Vector
from math import sin,cos,pi
src=Path(__file__).resolve().parents[1]/'Source'
bpy.ops.wm.read_factory_settings(use_empty=True)
pal={'Coal':(.048,.054,.060),'Iron':(.14,.17,.18),'Alloy':(.35,.38,.36),'Oxide':(.33,.052,.026),'Leather':(.063,.039,.023),'Seal':(.019,.018,.023),'Amber':(1,.28,.036),'Ivory':(.63,.58,.43),'Glass':(.016,.12,.14),'Phosphor':(.04,.72,.61),'Lamp':(1,.69,.33)}
pal['Canopy']=(.14,.23,.24)
materials={}
for name,col in pal.items():
 m=bpy.data.materials.new(name);m.diffuse_color=(*col,1);materials[name]=m
pieces=[];collections={}
def pt(v):return Vector((v[0]*.01,-v[1]*.01,v[2]*.01))
def mat(o,name):o.data.materials.append(materials[name]);pieces.append(o);return o
def bevel(o,width):
 if width:
    mod=o.modifiers.new('Radiused edges','BEVEL');mod.width=width*.01;mod.segments=3
    norm=o.modifiers.new('Panel normals','WEIGHTED_NORMAL');norm.keep_sharp=True
 return o
def box(c,dim,m,bev=1.3):
 bpy.ops.mesh.primitive_cube_add(size=1,location=pt(c));o=bpy.context.object;o.dimensions=Vector(dim)*.01;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);return mat(bevel(o,bev),m)
def rod(a,b,r,m,r2=None,n=18):
 v=pt(b)-pt(a);bpy.ops.mesh.primitive_cone_add(vertices=n,radius1=r*.01,radius2=(r if r2 is None else r2)*.01,depth=v.length,location=(pt(a)+pt(b))*.5)
 o=bpy.context.object;o.rotation_euler=v.to_track_quat('Z','Y').to_euler();return mat(bevel(o,min(.30,r*.1)),m)
def duct(path,r,m):
 for a,b in zip(path,path[1:]):rod(a,b,r,m,n=12)
def shell(levels,m,be=1.1):
 # Loft chamfered rings; variable footprint puts a bevel and a rake in the armor.
 vs=[];faces=[]
 for x,y,z,w,l,r in levels:
    for dx,dy in [(-w+r,-l),(w-r,-l),(w,-l+r),(w,l-r),(w-r,l),(-w+r,l),(-w,l-r),(-w,-l+r)]:vs.append(pt((x+dx,y+dy,z)))
 faces.append(tuple(range(8)));top=len(vs)-8;faces.append(tuple(reversed(range(top,top+8))))
 for j in range(len(levels)-1):
    for i in range(8):
        a=j*8+i;b=j*8+(i+1)%8;faces.append((a,a+8,b+8,b))
 m0=bpy.data.meshes.new(m);m0.from_pydata(vs,[],faces);m0.update();o=bpy.data.objects.new('Formed '+m,m0);bpy.context.collection.objects.link(o);return mat(bevel(o,be),m)
def bolt_face(x,y,z,n=1):
 rod((x,y,z),(x+1.0*n,y,z),1.85,'Alloy',n=6);rod((x+1.05*n,y,z),(x+1.25*n,y,z),.65,'Coal',n=6)
def ring_hub(x,z,r,m,sg=1):
 for a,b,rad,col in [(x-2,x,r+1.5,'Coal'),(x,x+2,r,m),(x+2,x+3,r*.64,'Iron'),(x+3,x+4,r*.29,'Alloy')]:
    rod((sg*a,0,z),(sg*b,0,z),rad,col,n=32)
 for i in range(6):bolt_face(sg*(x+2),cos(i*pi/3)*r*.8,z+sin(i*pi/3)*r*.8,sg)
def export(name):
 bpy.ops.object.select_all(action='DESELECT')
 for o in pieces:
    bpy.context.view_layer.objects.active=o
    for mod in list(o.modifiers):bpy.ops.object.modifier_apply(modifier=mod.name)
    o.select_set(True)
 bpy.context.view_layer.objects.active=pieces[0];bpy.ops.object.join();o=bpy.context.object
 bpy.context.scene.cursor.location=(0,0,0);bpy.ops.object.origin_set(type='ORIGIN_CURSOR');bpy.ops.object.transform_apply(location=False,rotation=True,scale=True);o.name='SM_Runner_'+name
 if name.endswith(('Upper','Lower')):
    for vertex in o.data.vertices:
        z=vertex.co.z
        q=max(0.,min(1.,(-z-.12)/.39))
        vertex.co.z-=.24*q*q*(3.-2.*q)
        vertex.co.x*=1.40
        vertex.co.y*=1.34
 if name.endswith('Foot'):
    for vertex in o.data.vertices:
        vertex.co.x*=1.20
        vertex.co.y*=1.18
 # Give formed faces with collapsed UVs a tangent basis for rough metal.
 mesh=o.data;uv=mesh.uv_layers.active or mesh.uv_layers.new(name='UVMap')
 for poly in mesh.polygons:
    loops=list(poly.loop_indices);coords=[uv.data[i].uv.copy() for i in loops]
    area=sum(a.x*b.y-a.y*b.x for a,b in zip(coords,coords[1:]+coords[:1]))
    if abs(area)>1e-10:continue
    axes=sorted(range(3),key=lambda j:abs(poly.normal[j]))[:2]
    for i in loops:
        pos=mesh.vertices[mesh.loops[i].vertex_index].co
        uv.data[i].uv=(pos[axes[0]],pos[axes[1]])
 bpy.ops.export_scene.fbx(filepath=str(src/(o.name+'.fbx')),use_selection=True,axis_forward='-Y',axis_up='Z',bake_anim=False,mesh_smooth_type='FACE')
 collections[name]=o;pieces.clear()
# Occupied upper hull: a suspended seat inside two inspection pods and a low nose.
shell([(0,-1,-16,41,39,11),(0,0,-9,54,50,11),(0,0,11,53,53,12),(0,0,20,45,47,10)],'Coal',2.1)
shell([(0,49,6,37,16,8),(0,53,17,40,14,8),(0,56,29,32,9,6)],'Oxide',1.8)
for sg in (-1,1):
    x=sg*54
    # A crossmember and capped bearing seats carry the wider-set leg pivots.
    rod((sg*34,0,0),(sg*62,0,0),10,'Iron',n=32)
    rod((sg*52,0,0),(sg*57,0,0),12,'Coal',n=32)
    shell([(x,-3,0,13,38,6),(x,-2,12,22,44,7),(x,-5,34,23,42,9),(x,-6,44,17,35,7)],'Iron',1.7)
    shell([(x,-5,18,23.6,42,8),(x,-5,36,23.5,42,8),(x,-8,41,20,38,7)],'Oxide')
    for i in range(9):
        y=-32+7*i;box((x,y,42),(25,3,2.2),'Seal',.6)
    for i in range(4):
        y=-29+i*18;bolt_face(sg*77.4,y,28,sg)
    box((x,38,25),(34,4,18),'Coal',2);box((x,40.4,25),(24,2.2,8),'Lamp',1)
    for j in (-1,1):box((x+j*11,41.7,25),(1,1.8,9),'Alloy',.3)
    duct([(sg*36,-48,21),(sg*42,-39,41),(sg*40,-19,55),(sg*37,11,52),(sg*31,35,30)],2.4,'Alloy')
    for j in range(6):box((sg*67,-31+j*10,9),(4.3,5.6,2.0),'Ivory',.45)
    # Replaceable flank plates, a slotted service door, tail markers and exhaust.
    box((sg*77.8,-6,27),(1.4,45,13),'Iron',.6)
    for j in range(7):
        box((sg*78.7,-23+j*5.8,27),(1,2.7,8),'Seal',.35)
    box((x,-48.1,29),(25,1.7,8),'Coal',.8)
    for dx in (-7,0,7):box((x+dx,-49.1,29),(4.5,1.1,2.1),'Amber',.3)
    for dx in (-7,7):
        rod((x+dx,-44,12),(x+dx,-50,13),4,'Iron',n=20)
        rod((x+dx,-49,13),(x+dx,-50.4,13),2.85,'Seal',n=18)
    # shock-isolating seat stays and grips
    rod((sg*14,-9,20),(sg*20,-21,36),2.4,'Alloy')
    rod((sg*23,12,21),(sg*26,31,72),2.35,'Iron');rod((sg*26,31,72),(sg*25,30,81),2.2,'Seal')
    box((sg*30,21,63),(9,16,7),'Coal',1.5)
    for j in range(3):box((sg*(27.6+j*2.3),23,67),(1.2,3,1),'Amber',.2)
# seat, back and strapped tool case
shell([(0,-9,20,19,17,4),(0,-9,40,15,15,4)],'Coal')
box((0,-12,46),(47,44,7),'Iron',2);box((0,-11,52),(45,42,6),'Leather',2.5)
box((0,-31,72),(44,7,44),'Coal',3);box((0,-26.5,72),(40,3,37),'Leather',2)
for i in range(5):box((0,-24.6,59+i*6),(34,1.3,1.1),'Seal',.4)
box((0,-37,41),(49,20,26),'Coal',2.5)
for x in (-17,17):box((x,-37,55),(3.5,19,1.5),'Ivory',.5)
rod((0,45,22),(0,47,64),3,'Coal');box((0,48,68),(31,5,16),'Iron',1.4);box((0,45,69),(26,1.4,11),'Glass',.6)
for j in range(6):
 box((-10,44,66+j*1.1),(2+j*1.3,.65,.35),'Phosphor',.05)
for j in range(6):box((4+j*1.6,44,69),(1,.65,1.1+(j%3)*1.5),'Amber',.08)
for x in (-17,17):
    rod((x,26,18),(x,54,17),1.6,'Iron');box((x,54,18),(14,19,2.7),'Coal',.8)
    for j in range(4):box((x,49+j*3,19.9),(10,.8,.8),'Alloy',.15)
for x in (-13,13):
 for j in range(6):box((x,67,11+j*1.5),(15,1.4,.75),'Seal',.18)
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from pump_cockpit_shell import fabricate
fabricate(globals())
export('Cradle')
for sg,side in [(-1,'Port'),(1,'Starboard')]:
    enamel='Oxide' if sg<0 else 'Alloy'
    # Articulated links are modelled from proximal joint to distal joint along -Z.
    ring_hub(10,0,13,enamel,sg)
    shell([(0,0,-61,8,8,2.8),(0,-1,-46,11.5,11,3),(0,1,-21,14,14,4),(0,0,-5,10,12,4)],'Iron',1.25)
    shell([(sg*3,2,-50,10,10,4),(sg*3,3,-35,13,13,3.7),(sg*3,1,-11,13,14,4)],enamel)
    for j in range(4):box((sg*16,-3,-18-j*5),(1.6,12,2),'Coal',.4)
    rod((-sg*9,10,-12),(-sg*8,9,-36),3.8,'Coal');rod((-sg*8,9,-36),(-sg*8,6,-59),2.0,'Alloy')
    duct([(sg*3,-12,-7),(sg*9,-18,-23),(sg*10,-16,-40),(sg*4,-9,-60)],1.7,'Seal')
    # Cast hip gearbox. The housing narrows at the clevis so the other
    # link can fold under it without an armor-to-armor intersection.
    shell([(0,-1,-55,8,10,4),(0,-2,-43,15,16,6),(sg*2,-2,-28,19,20,7),
           (sg*2,-1,-14,20,20,7),(0,0,-7,15,16,6)],'Iron',1.65)
    shell([(sg*3.5,0,-42,12,14,4),(sg*4.5,-2,-31,16,18,6),
           (sg*4.5,-2,-15,17.5,19,7),(sg*3,-1,-10,14,17,5)],enamel,1.55)
    ring_hub(17,-19,12,'Iron',sg)
    for j in range(3):
        box((sg*21,-7+j*5,-27),(1.5,2.1,8),'Seal',.55)
    rod((-sg*13,-10,-15),(-sg*12,-12,-41),4.0,'Coal',n=20)
    rod((-sg*12,-12,-41),(-sg*9,-7,-57),2.45,'Alloy',n=20)
    export(side+'Upper')
    ring_hub(10,0,11.7,'Alloy',sg)
    shell([(0,1,-62,7,8,2),(0,0,-48,10,8,3),(0,-1,-20,11,12,3),(0,0,-4,8,8,2)],'Coal')
    shell([(sg*2,3,-55,8,8,3),(sg*2,3,-41,10,10,3),(sg*2,3,-18,12,12,4)],enamel,1.2)
    for j in range(3):box((sg*13,2,-24-j*4),(1.1,13,1.25),'Ivory',.2)
    rod((0,-10,-7),(0,-13,-36),4,'Iron');rod((0,-13,-36),(0,-6,-59),2.3,'Alloy')
    # Angled shin guard, raised knee cap and the exposed ankle linkage.
    shell([(0,4,-56,6,8,2.7),(0,6,-46,9,10,3),(sg*1.3,6,-27,12,13,4),(sg*2.2,4,-17,12,11,4)],'Iron',1.6)
    shell([(sg*5,0,-17,7,10,2.8),(sg*4,1,-8,12.5,15,4),(sg*3,0,1,11.5,12,4),(sg*2,-1,5,7.5,9,3)],enamel,1.8)
    rod((sg*8,-10,-45),(sg*8,-10,-32),2.8,'Iron')
    rod((sg*8,-10,-56),(sg*8,-10,-43),1.65,'Alloy',n=22)
    # A short dark bearing gap separates the knee from the sloped shin.
    # Broad cheeks and a taper down to the ankle give the shin its own mass.
    shell([(0,1,-57,8,9,3),(0,3,-48,12,15,5),(sg,-1,-29,19,20,7),
           (sg,0,-19,18,19,6),(0,0,-16,14,15,5)],'Iron',1.65)
    shell([(0,10,-52,7,5,2.8),(sg,15,-44,11,7,3.5),(sg*2,16,-28,17,9,5),
           (sg*2,13,-20,14,9,4.5)],enamel,1.6)
    shell([(sg*4,-3,-15,12,11,4),(sg*4,-4,-8,16,17,6),
           (sg*3,-3,0,15,17,6),(sg*2,-2,4,10,12,4)],'Iron',1.6)
    ring_hub(16,-4,10,'Alloy',sg)
    for j in range(3):
        box((sg*18,-9+j*5,-30),(2,2,7),'Seal',.45)
    for x in (-11,11):
        rod((x,-9,-47),(x,-8,-38),3.3,'Coal',n=16)
        rod((x,-6,-57),(x,-9,-46),2.05,'Alloy',n=16)
    export(side+'Lower')
    # Splayed three-toe contact and rear heel pad, with replaceable soles.
    shell([(0,4,-9,11,17,5),(0,4,-5,14,18,5),(0,2,6,12,14,4),(0,-1,12,8,9,3)],'Iron')
    ring_hub(11,3,7.4,enamel,sg)
    for dx,dy in [(-11,20),(0,25),(11,20),(0,-17)]:
        shell([(dx,dy,-11,6,11,2),(dx,dy,-8.5,6.5,11.5,2.5),(dx,dy-1,-2,5.7,10,2.5),(dx*.94,dy-2,1,4,7,2)],enamel)
        box((dx,dy,-11.7),(12,20,2),'Seal',.55)
    # A continuous armored instep covers the individual contact pads.
    shell([(0,10,-8,15,20,5),(0,11,-5.5,18,23,6),(0,11,0,17,22,6),
           (0,6,6.8,12,14,4.2)],'Iron',1.15)
    shell([(0,21,-5.5,14,14,4),(0,22,-1,14.5,14,5),(0,20,2.5,12,11,4)],
          enamel,1.0)
    export(side+'Foot')
# Lay out the neutral assembly for Blender while the FBXs keep their joint-local origins.
collections['Cradle'].location=pt((0,0,153))
for sg,side in [(-1,'Port'),(1,'Starboard')]:
 hip=Vector((sg*60,0,153));ankle=Vector((sg*79,0,13))
 axis=(ankle-hip).normalized();bend=Vector((sg*.17,-1,0))
 bend=(bend-axis*axis.dot(bend)).normalized()
 knee=(hip+ankle)*.5+bend*math.sqrt(86**2-((ankle-hip).length*.5)**2)
 for suffix,a,b in [('Upper',hip,knee),('Lower',knee,ankle),('Foot',ankle,None)]:
    o=collections[side+suffix];o.location=pt(a)
    if b is not None:
        o.rotation_mode='QUATERNION';o.rotation_quaternion=Vector((0,0,-1)).rotation_difference((pt(b)-pt(a)).normalized())
m=bpy.data.materials['Canopy']
m.diffuse_color=(.10,.24,.27,.16)
m.use_nodes=True
p=m.node_tree.nodes.get('Principled BSDF')
p.inputs['Base Color'].default_value=(.79,.93,.94,1.)
p.inputs['Roughness'].default_value=.12
p.inputs['Transmission Weight'].default_value=.96
p.inputs['IOR'].default_value=1.47
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            view=area.spaces.active
            view.region_3d.view_location=(0,0,1.49)
            view.region_3d.view_distance=5.85
            view.region_3d.view_rotation=Vector((3.4,5.0,-1.4)).to_track_quat('-Z','Y')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(src/'Sump_Runner.blend'),compress=True)
print('EX47 SUCCESS')
