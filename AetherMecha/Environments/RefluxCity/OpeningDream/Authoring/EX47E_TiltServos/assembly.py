"""Fit a cast gearhead and an indexed output hub to each existing lamp trunnion."""
from pathlib import Path
import ast,bpy,bmesh,math
from math import sin,cos,pi,tau
from mathutils import Vector as V
from mathutils.kdtree import KDTree
here=Path(__file__).resolve().parent;root=here.parents[1];out=root/'Source/EX47E_TiltServos'
industrial=here.parent/'EX47E_Industrial'
def library(path,names):
    tree=ast.parse(path.read_text());nodes=[n for n in tree.body if getattr(n,'name',None) in names]
    assert len(nodes)==len(names);exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),globals())
library(root.parent/'DreamsTunnel/Authoring/tunnel.py',{'Batch','tube'})
library(industrial/'castings.py',{'panel','sleeve'})
library(industrial/'model.py',{'bolt','rail','sweep','smooth_path'})
library(here.parent/'EX47E_Survey/assembly.py',{'export'})
scene=bpy.context.scene
def remove_original_ears(ob):
    # Keep the pan bearing, crossbar and feed. Replace only the two plain straps and their exposed bolts.
    global g
    g=Batch()
    for s in (-1,1):
        panel([(s*.155,y,z) for y,z in [(-.033,.025),(.027,.033),(.039,.012),(.043,-.113),(.017,-.168),(-.016,-.167),(-.039,-.093),(-.041,.004)]],(s,0,0),.012,'Steel')
        bolt((s*.157,0,0),(s,0,0),.020)
        sleeve((s*.145,.007,-.153),(s*.028,0,-.181),.022,'Steel')
    rail([(-.052,.006,-.181),(-.126,.050,-.156),(-.151,.065,-.103),(-.15,.065,-.035),(-.149,.029,0)],.008,'Rubber')
    kd=KDTree(len(g.v))
    for i,p in enumerate(g.v):kd.insert(p,i)
    kd.balance();bm=bmesh.new();bm.from_mesh(ob.data)
    points={v for v in bm.verts if kd.find(v.co)[2]<.000015}
    faces=[f for f in bm.faces if all(v in points for v in f.verts)];assert len(faces)==len(g.faces),(len(faces),len(g.faces))
    bmesh.ops.delete(bm,geom=faces,context='FACES');bm.to_mesh(ob.data);bm.free()
def add_batch(ob,group=None):
    m=bpy.data.meshes.new('Machined additions');m.from_pydata(g.v,[],g.faces);m.update()
    for n in g.materials:m.materials.append(bpy.data.materials[n])
    m.polygons.foreach_set('material_index',g.mi);uv=m.uv_layers.new(name=ob.data.uv_layers.active.name)
    uv.data.foreach_set('uv',[v for pair in g.uv for v in pair])
    bm=bmesh.new();bm.from_mesh(m);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000006)
    for f in bm.faces:f.smooth=len(f.verts)==4 and f.calc_area()<.010
    for e in bm.edges:e.smooth=e.is_manifold and e.calc_face_angle(0.)<.52
    bm.to_mesh(m);bm.free();tmp=bpy.data.objects.new('Machining',m);scene.collection.objects.link(tmp)
    if group:
        vg=tmp.vertex_groups.new(name=group);vg.add(list(range(len(m.vertices))),1.,'REPLACE')
    tmp.matrix_world=ob.matrix_world.copy();bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True);tmp.select_set(True);bpy.context.view_layer.objects.active=ob;bpy.ops.object.join()
def ring(x,r,cy=0.,cz=0.,n=64):
    return [(x,cy+r*cos(i*tau/n),cz+r*sin(i*tau/n)) for i in range(n)]
def belt(a,b,mat,s):
    for i in range(len(a)):
        p=(a[i-1],a[i],b[i],b[i-1])
        g.face(p if s>0 else p[::-1],mat)
def skin(rows,materials,s):
    for i,row in enumerate(rows):belt(row,rows[(i+1)%len(rows)],materials[i],s)
def annulus(s,spec):
    skin([ring(s*x,r) for x,r,m in spec],[m for x,r,m in spec],s)
def polygon_radius(profile,theta):
    # Distance to the edge of a convex outline viewed from the shaft centre.
    y,z=cos(theta),sin(theta);hits=[]
    for (ya,za),(yb,zb) in zip(profile,profile[1:]+profile[:1]):
        dy,dz=yb-ya,zb-za;den=y*dz-z*dy
        if abs(den)<1.e-9:continue
        t=(ya*dz-za*dy)/den;u=(ya*z-za*y)/den
        if t>0 and -.00001<=u<=1.00001:hits.append(t)
    return min(hits)
def outline(s,x,profile,scale=1.):
    return [(s*x,scale*r*cos(a),scale*r*sin(a)) for a in [i*tau/64 for i in range(64)] for r in [polygon_radius(profile,a)]]
def shell(s,profile,bore,stations,materials):
    rows=[ring(s*stations[0][0],bore),*[outline(s,x,profile,f) for x,f in stations],ring(s*stations[-1][0],bore)]
    skin(rows,materials,s)
def fastener(s,x,y,z,r):
    tube((s*x,y,z),(s*(x+.0015),y,z),r,'Graphite',18)
    tube((s*(x+.0015),y,z),(s*(x+.004),y,z),r*.73,'Steel',6)
    tube((s*(x+.00395),y,z),(s*(x+.0042),y,z),r*.29,'Graphite',6)
def gearbox(s):
    # Each fork has a bored trunnion. The outboard cheek also carries the motor body.
    ear=[(-.048,.030),(-.026,.053),(.021,.056),(.052,.034),(.059,.005),(.048,-.098),(.021,-.167),(-.017,-.168),(-.044,-.087),(-.053,-.008)]
    cover=[(-.068,.020),(-.046,.057),(-.018,.070),(.026,.070),(.061,.041),(.117,.013),(.138,-.024),(.134,-.070),(.107,-.088),(.043,-.086),(-.030,-.066),(-.064,-.034)]
    for face in (s,-s):
        shell(face,ear,.0413,[(.148,.955),(.152,1.),(.162,1.),(.165,.96)],['Steel','Steel','Graphite','Steel','Steel','Graphite'])
        sleeve((face*.155,.008,-.156),(face*.115,.008,-.184),.012,'Steel')
        sleeve((face*.115,.008,-.184),(face*.038,0,-.194),.012,'Steel')
    shell(s,cover,.036,[(.162,.94),(.168,1.),(.189,1.),(.191,.99),(.213,.982),(.224,.916)],['Graphite','Steel','Graphite','Rubber','Porcelain','Porcelain','Porcelain','Graphite'])
    annulus(s,[(.224,.057,'Steel'),(.229,.058,'Graphite'),(.235,.054,'Steel'),(.235,.0348,'Graphite'),(.224,.0348,'Steel')])
    # Brushless motor and longitudinal cooling fins sit over the pinion at the back of the reducer.
    cy,cz=.080,-.030
    def motor(a,b,r,r2,mat,n=32):tube((s*a,cy,cz),(s*b,cy,cz),r,mat,n,r2)
    motor(.206,.226,.041,.044,'Steel');motor(.226,.281,.041,.041,'Graphite',36);motor(.281,.288,.042,.038,'Steel')
    motor(.288,.294,.038,.031,'Graphite');motor(.294,.296,.021,.021,'Steel')
    for i in range(10):
        a=tau*i/10;y=cy+.042*cos(a);z=cz+.042*sin(a)
        tube((s*.228,y,z),(s*.278,y,z),.0048,'Steel',5)
    for y,z in [(-.047,.032),(.016,.052),(.096,-.067),(-.039,-.045)]:fastener(s,.225,y,z,.0064)
    # An enclosed power gland on the rear face and a flexible return down the rotating fork.
    tube((s*.235,.114,-.036),(s*.235,.135,-.036),.010,'Graphite',12)
    tube((s*.235,.126,-.036),(s*.235,.138,-.036),.0102,'Steel',6)
    rail([(s*.235,.137,-.036),(s*.232,.152,-.048),(s*.214,.150,-.087),(s*.183,.104,-.115),(s*.161,.054,-.129),(s*.147,.021,-.155)],.0055,'Rubber')
    for a in (-.76,-.40,0.,.40,.76):
        y=.051*cos(a);z=.051*sin(a)
        tube((s*.2355,y*.89,z*.89),(s*.2355,y,z),.0017,'Stripe',6)
    annulus(-s,[(.163,.049,'Graphite'),(.170,.050,'Steel'),(.177,.045,'Graphite'),(.177,.024,'Steel'),(.163,.024,'Graphite')])
def output_shaft(s):
    # This part is rigid to the tilting reflector. The stator and index scale follow only pan.
    for face,end,r in [(s,.237,.032),(-s,.179,.022)]:
        tube((face*.144,0,0),(face*end,0,0),r,'Graphite',48)
        tube((face*(end-.001),0,0),(face*(end+.003),0,0),r*.965,'Steel',48)
        tube((face*(end+.003),0,0),(face*(end+.004),0,0),r*.73,'Graphite',32)
        tube((face*(end+.0045),r*.32,0),(face*(end+.0045),r*.91,0),.0028 if face==s else .0019,'Stripe',6)
for s,side in [(-1,'Port'),(1,'Starboard')]:
    for prefix in ('Gimbal','Lamp'):
        ob=bpy.data.objects[prefix+side]
        if ob.data.users>1:ob.data=ob.data.copy()
        if prefix=='Gimbal':remove_original_ears(ob)
        g=Batch()
        if prefix=='Gimbal':gearbox(s)
        else:output_shaft(s)
        add_batch(ob);export(ob,prefix+side)
# Fit the rear warning plate and the overhead avionics to the stationary carriage.
exec(compile((here/'instruments.py').read_text(),str(here/'instruments.py'),'exec'))
# Blender material preview of the warm air: animated refractive microgradients on top of the existing mist volume.
m=bpy.data.materials['ExhaustMist'];nt=m.node_tree;add=nt.nodes.new;link=nt.links.new
uv=add('ShaderNodeTexCoord');noise=add('ShaderNodeTexNoise');noise.noise_dimensions='4D'
noise.inputs['Scale'].default_value=4.;noise.inputs['Detail'].default_value=1.7;noise.inputs['W'].driver_add('default_value').driver.expression='frame*.032'
link(uv.outputs['Generated'],noise.inputs['Vector']);bump=add('ShaderNodeBump');bump.inputs['Strength'].default_value=.34;bump.inputs['Distance'].default_value=.023;link(noise.outputs['Fac'],bump.inputs['Height'])
ref=add('ShaderNodeBsdfRefraction');ref.inputs['IOR'].default_value=1.013;ref.inputs['Roughness'].default_value=0.;link(bump.outputs['Normal'],ref.inputs['Normal'])
sep=add('ShaderNodeSeparateXYZ');link(uv.outputs['Generated'],sep.inputs[0]);ax=add('ShaderNodeValToRGB');link(sep.outputs['Z'],ax.inputs[0]);cr=ax.color_ramp;cr.elements[0].color=(0,0,0,1);cr.elements[1].color=(0,0,0,1);cr.elements.new(.26).color=(1,1,1,1);cr.elements.new(.58).color=(.76,.76,.76,1);cr.interpolation='EASE'
mix=add('ShaderNodeMixShader');fac=add('ShaderNodeMath');fac.operation='MULTIPLY';link(ax.outputs[0],fac.inputs[0]);fac.inputs[1].driver_add('default_value').driver.expression='.65*min(1,max(0,(frame-833)/25))'
link(fac.outputs[0],mix.inputs[0]);link(add('ShaderNodeBsdfTransparent').outputs[0],mix.inputs[1]);link(ref.outputs[0],mix.inputs[2]);link(mix.outputs[0],nt.nodes['Material Output'].inputs['Surface'])
scene.frame_set(853);bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'EX47E_TiltServos.blend'),compress=True)
print('DRIVES READY',flush=True)
