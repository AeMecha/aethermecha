"""A cut-crystal rocks glass, a separate meniscus, and three hand-cut ice cubes."""
import bpy,math,random
from pathlib import Path
from mathutils import Vector
S=Path(__file__).resolve().parents[1]/'Source';bpy.ops.wm.read_factory_settings(use_empty=True)
mats={n:bpy.data.materials.new(n) for n in ('Crystal','Azure','Ice','Bubbles')}
def vessel(name,profile,material):
    edges=96;verts=[];faces=[]
    for r,z,flute in profile:
        for j in range(edges):
            t=j*math.tau/edges;radius=(r+flute*(.5+.5*math.cos(12*t)))*.01
            verts.append((radius*math.cos(t),radius*math.sin(t),z*.01))
    for i in range(len(profile)-1):
        for j in range(edges):
            a=i*edges+j;b=i*edges+(j+1)%edges;faces.append((a,b,b+edges,a+edges))
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update()
    o=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(o);o.data.materials.append(mats[material])
    for face in mesh.polygons:face.use_smooth=True
vessel('Twelve flute tumbler',[(.02,.05,0),(3.86,.05,.1),(4.0,.24,.14),(4.13,1.44,.17),(4.23,3.7,.13),(4.48,9.35,.015),(4.46,9.47,0),(4.27,9.48,0),(4.18,9.33,0),(3.90,1.55,.045),(.02,1.5,0)],'Crystal')
vessel('Blue cloud cordial',[(.02,1.53,0),(3.89,1.54,.04),(4.08,7.65,0),(4.1,7.79,0),(3.89,7.71,0),(.01,7.69,0)],'Azure')
for i,(x,y,z,angle) in enumerate([(-1.28,1.62,7.3,.26),(1.06,-1.32,6.95,-.34),(1.26,1.09,4.48,-.74)]):
    bpy.ops.mesh.primitive_cube_add(size=.0335,location=(.01*x,.01*y,.01*z))
    o=bpy.context.object;o.rotation_euler=(.15*math.cos(i*2.1),.14*math.sin(i),angle)
    b=o.modifiers.new('Melted corners','BEVEL');b.width=.0039;b.segments=4;bpy.ops.object.modifier_apply(modifier=b.name)
    o.data.materials.append(mats['Ice'])
rng=random.Random(41)
for i in range(32):
    a=rng.random()*math.tau;r=.032*rng.random()**.32
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=rng.uniform(.00045,.00094),location=(math.cos(a)*r,math.sin(a)*r,rng.uniform(.02,.074)))
    bpy.context.object.data.materials.append(mats['Bubbles'])
bpy.ops.object.select_all(action='SELECT');bpy.context.view_layer.objects.active=next(o for o in bpy.context.scene.objects if o.name=='Twelve flute tumbler')
bpy.ops.object.join();bpy.context.object.name='SM_AzureCloud'
bpy.ops.export_scene.fbx(filepath=str(S/'SM_AzureCloud.fbx'),add_leaf_bones=False,apply_unit_scale=True,axis_forward='-Z',axis_up='Y')

# Break the service props into movable pieces. All pivots share the glass axis;
# the bottle pivots at its pourer so the film can follow the tip into the drink.
def export_meshes(name,objects):
    bpy.ops.object.select_all(action='DESELECT')
    for ob in objects:ob.select_set(True)
    bpy.context.view_layer.objects.active=objects[0]
    if len(objects)>1:bpy.ops.object.join()
    ob=bpy.context.object;ob.name=name
    bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    bpy.ops.export_scene.fbx(filepath=str(S/(name+'.fbx')),use_selection=True,object_types={'MESH'},
                             apply_unit_scale=True,axis_forward='-Z',axis_up='Y')
    return ob
joined=bpy.context.object
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.separate(type='MATERIAL');bpy.ops.object.mode_set(mode='OBJECT')
parts={ob.data.materials[0].name:ob for ob in bpy.context.scene.objects if ob.type=='MESH'}
export_meshes('SM_Azure_Tumbler',[parts['Crystal']]);export_meshes('SM_Azure_Cordial',[parts['Azure'],parts['Bubbles']])
bpy.ops.mesh.primitive_cube_add(size=.0335);ob=bpy.context.object
modifier=ob.modifiers.new('Soft cut corners','BEVEL');modifier.width=.0042;modifier.segments=5;bpy.ops.object.modifier_apply(modifier=modifier.name)
ob.data.materials.append(mats['Ice']);export_meshes('SM_Azure_Ice',[ob])
for n in ('Bottle','Foil','Stopper'):mats[n]=bpy.data.materials.new(n)
before=set(bpy.context.scene.objects)
vessel('Indigo decanter',[(.01,-23.8,0),(2.80,-23.8,.03),(3.32,-23.1,.08),(3.37,-21.9,.11),(3.37,-10.2,.11),
        (3.30,-9.5,.07),(2.75,-8.5,.04),(1.26,-7.15,0),(1.05,-6.65,0),(1.02,-4.05,0),(.05,-4.05,0)],'Bottle')
for z in (-20.,-14.5,-10.4):
    vessel('Applied brass',( (3.41,z-.105,.10),(3.45,z-.08,.10),(3.45,z+.08,.10),(3.41,z+.105,.10)), 'Foil')
vessel('Etched neck wrap',[(1.11,-6.60,0),(1.16,-6.5,0),(1.17,-4.4,0),(1.23,-4.3,0),(1.20,-4.1,0),(.51,-3.96,0)],'Foil')
vessel('Spout',[(.58,-4.08,0),(.56,-3.63,0),(.52,-.9,0),(.54,-.16,0),(.51,0,0),(.435,0,0),(.43,-.29,0)],'Stopper')
export_meshes('SM_Azure_Decanter',list(set(bpy.context.scene.objects)-before))
vessel('Cordial thread',[(.53,0,0),(.47,.04,0),(.27,.12,0),(.18,.6,0),(.24,.97,0),(.24,1.,0)],'Azure')
export_meshes('SM_Azure_Pour',[bpy.data.objects['Cordial thread']])
