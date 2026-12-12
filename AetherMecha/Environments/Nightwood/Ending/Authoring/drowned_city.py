"""Three flooded reinforced-concrete ruins. Dimensions in meters; origin is sea level."""
import bpy, math, random
from pathlib import Path
from mathutils import Vector
root = Path(__file__).resolve().parents[1] / 'Source'
for variant, name in enumerate(('LiftCore','Terraces','SplitPylon')):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rng = random.Random(7311 + variant)
    verts=[]; faces=[]; slots=[]
    def prism(footprint,bottom,tops,slot=0):
        n=len(footprint); k=len(verts)
        if isinstance(tops,(float,int)): tops=[tops]*n
        verts.extend((x,y,bottom) for x,y in footprint)
        verts.extend((x,y,z) for (x,y),z in zip(footprint,tops))
        faces.extend([tuple(k+i for i in reversed(range(n))),tuple(k+n+i for i in range(n))])
        slots.extend([slot]*2)
        for i in range(n):
            j=(i+1)%n; faces.append((k+i,k+j,k+n+j,k+n+i));slots.append(slot)
    def rect(x,y,w,d):return [(x,y),(x+w,y),(x+w,y+d),(x,y+d)]
    def broken_wall(x,y,w,d,top,along=True):
        total=w if along else d; segments=max(5,round(total/.83))
        axis=[total*j/segments for j in range(segments+1)]
        z=[top+rng.uniform(-.65,.65)-2.4*math.exp(-((a/total-.72)/.085)**2) for a in axis]
        for j,(a,b) in enumerate(zip(axis,axis[1:])):
            if along:prism(rect(x+a,y,b-a,d),-5,[z[j],z[j+1],z[j+1],z[j]])
            else:prism(rect(x,y+a,w,b-a),-5,[z[j],z[j],z[j+1],z[j+1]])
    def rod(x,y,z,h):
        n=5;prism([(x+.043*math.cos(i*math.tau/n),y+.043*math.sin(i*math.tau/n)) for i in range(n)],z,z+h,1)
    if variant==0:
        broken_wall(-4,-3,8,.95,35)
        broken_wall(-4,-3,.82,6.1,32,False)
        broken_wall(2.9,-3,.77,5.5,27,False)
        for floor in range(1,8):
            z=3.5*floor; reach=max(1.2,9.-floor*.74+rng.random()*1.3)
            prism([(-3.8,-2.7),(3.7,-2.7),(4.1,reach-.9),(1.9,reach-.45),(.7,reach-1.19),(-1.1,reach+.2),(-3.8,reach-.4)],z,z+.47)
        for x,y,h in [(-3,6.,17),(2.4,5.1,14),(-2.9,4.4,22)]:prism(rect(x,y,.56,.67),-3,h)
        for i in range(11):rod(-3.5+i*.65,-2.5,33.8,rng.uniform(.9,2.8))
    elif variant==1:
        broken_wall(-9,-2,17,1.,13.2)
        broken_wall(-7,-2,.9,6.,18,False)
        for j in range(4):
            z=2.1+j*3.4;stop=9.6-j*1.7
            prism([(-9,-2),(stop+1,-2),(stop,3.6),(stop-1,5.),(stop-2.4,4.7),(stop-3.1,5.6),(-9,5.6)],z,z+.64)
        for x in (-8.2,-3.5,.7,5.8):prism(rect(x,4,.64,.66),-3,11.8 if x<2 else 6.)
    else:
        broken_wall(-4,-1.9,5.1,.94,29)
        broken_wall(-4,-1.9,.96,3.8,28,False)
        broken_wall(2.4,-1.9,3.4,.98,21.4)
        for z in (4.1,8.7,13.3):
            prism([(-3,-1.1),(3.4,-1.1),(3.3,1.0),(2.6,1.4),(.45,.63),(-3,1.15)],z,z+.68)
        for i in range(6):rod(-2.7+i*.70,-1.5,27.7,rng.uniform(.8,2.3))
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update()
    ob=bpy.data.objects.new('SM_Drowned'+name,mesh);bpy.context.collection.objects.link(ob)
    for label in ('Spalled salt concrete','Oxidized reinforcement'):mesh.materials.append(bpy.data.materials.new(label))
    for p,s in zip(mesh.polygons,slots):p.material_index=s
    ob.select_set(True);bpy.context.view_layer.objects.active=ob
    bpy.ops.export_scene.fbx(filepath=str(root/(ob.name+'.fbx')),use_selection=True,axis_forward='-Y',axis_up='Z',bake_anim=False)
