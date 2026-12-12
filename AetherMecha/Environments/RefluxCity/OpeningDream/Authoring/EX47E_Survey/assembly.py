"""Build the EX-47E survey refit on the existing animated Blender delivery."""
import bpy,bmesh,sys,math
from pathlib import Path
from mathutils import Vector as V
from math import pi,tau,cos,sin
here=Path(__file__).resolve().parent;sys.path.insert(0,str(here))
from design import *
out=here.parents[1]/'Source/EX47E_Survey'
scene=bpy.context.scene;scene.frame_set(820);cab=bpy.data.objects['Carriage']
# Remove the two disconnected rubber standpipes by material, measured extent and vertex count.
bm=bmesh.new();bm.from_mesh(cab.data);seen=set();pipes=[]
for vert in bm.verts:
    if vert in seen:continue
    group=set();stack=[vert]
    while stack:
        v=stack.pop()
        if v in group:continue
        group.add(v);stack.extend(e.other_vert(v) for e in v.link_edges)
    seen.update(group)
    if len(group)==176 and all(.40<abs(v.co.x)<.72 and -.72<v.co.y<-.55 and 1.02<v.co.z<1.55 for v in group):
        assert {cab.data.materials[f.material_index].name for v in group for f in v.link_faces}=={'Rubber'}
        pipes.append(group)
assert len(pipes)==2
bmesh.ops.delete(bm,geom=list(pipes[0]|pipes[1]),context='VERTS');bm.to_mesh(cab.data);bm.free()

def export(ob,name):
    # Export mesh coordinates about the joint, independent of its animated world pose.
    temp=ob.copy();temp.animation_data_clear();temp.parent=None
    temp.rotation_mode='XYZ';temp.location=(0,0,0);temp.rotation_euler=(0,0,0);temp.scale=(1,1,1)
    scene.collection.objects.link(temp);bpy.ops.object.select_all(action='DESELECT')
    temp.select_set(True);bpy.context.view_layer.objects.active=temp
    bpy.ops.export_scene.fbx(filepath=str(out/('SM_EX47E_'+name+'.fbx')),use_selection=True,object_types={'MESH'},bake_anim=False,axis_forward='-Y',axis_up='Z',mesh_smooth_type='FACE')
    bpy.data.objects.remove(temp,do_unlink=True)
export(cab,'Carriage')
for side in ('Port','Starboard'):
    arm=bpy.data.objects['Gauntlet'+side];m=arm.data
    old=[v.co.copy() for v in m.vertices]
    for v in m.vertices:
        x,y,z=v.co;u=-z
        # Retain the interfaces at both ends. Taper more strongly below mid-forearm.
        w=ease((u-.135)/.125)*(1-ease((u-.70)/.17));t=ease((u-.23)/.44)
        v.co.x=x*(1-w*(.17+.16*t));v.co.y=y*(1-w*(.13+.15*t))-.012*w*t
    m.update();export(arm,arm.name)
    for z in (.33,.53,.67):
        ids=[i for i,p in enumerate(old) if abs(p.z+z)<.05]
        def width(xs):return max(xs)-min(xs)
        print('GAUNTLET SECTION',side,z,round(width([m.vertices[i].co.x for i in ids])/width([old[i].x for i in ids]),3))
# Geometry authored in Unreal local space. Mirror Y exactly once for Blender/FBX.
def bl(p):return (p[0],-p[1],p[2])
class Surface:
    def __init__(self):self.pts=[];self.fs=[];self.mi=[];self.mats=[]
    def face(self,points,mat):
        if mat not in self.mats:self.mats.append(mat)
        first=len(self.pts);self.pts.extend(bl(p) for p in reversed(points))
        self.fs.append(list(range(first,len(self.pts))));self.mi.append(self.mats.index(mat))
    def build(self,name,bevel=0):
        m=bpy.data.meshes.new(name);m.from_pydata(self.pts,[],self.fs);m.update()
        for n in self.mats:m.materials.append(bpy.data.materials[n])
        m.polygons.foreach_set('material_index',self.mi)
        uv=m.uv_layers.new(name='Tooling')
        for f in m.polygons:
            axis=max(range(3),key=lambda i:abs(f.normal[i]));i,j=((1,2),(0,2),(0,1))[axis]
            for loop in f.loop_indices:
                p=m.vertices[m.loops[loop].vertex_index].co;uv.data[loop].uv=(p[i]*4,p[j]*4)
        b=bmesh.new();b.from_mesh(m);bmesh.ops.remove_doubles(b,verts=list(b.verts),dist=.000005)
        for e in b.edges:e.smooth=e.is_manifold and e.calc_face_angle(0.)<.51
        for f in b.faces:f.smooth=f.calc_area()<.013
        b.to_mesh(m);b.free();m.update();o=bpy.data.objects.new(name,m);scene.collection.objects.link(o)
        if bevel:
            q=o.modifiers.new('Formed edges','BEVEL');q.width=bevel;q.segments=2;q.limit_method='ANGLE'
            n=o.modifiers.new('Machined normals','WEIGHTED_NORMAL');n.keep_sharp=True
        export(o,name);return o
def rings(rows,mat,loop=False):
    for a,b in zip(rows,rows[1:]+([rows[0]] if loop else [])):
        for i in range(len(a)):g.face([a[i-1],a[i],b[i],b[i-1]],mat)
def circ(r,z,n=64,scale=(1,1),cx=0,cy=0):
    return [V((cx+r*scale[0]*cos(tau*i/n),cy+r*scale[1]*sin(tau*i/n),z)) for i in range(n)]
def cyl(a,b,r,mat,n=12):
    a,b=V(a),V(b);dz=(b-a).normalized();u=dz.cross(V((0,0,1)) if abs(dz.z)<.95 else V((0,1,0))).normalized();v=dz.cross(u)
    row=[r*(u*cos(tau*i/n)+v*sin(tau*i/n)) for i in range(n)]
    p=[a+d for d in row];q=[b+d for d in row];rings([p,q],mat);g.face(p[::-1],mat);g.face(q,mat)
def line(pts,r,mat,n=8):
    for a,b in zip(pts,pts[1:]):cyl(a,b,r,mat,n)
def shell(spec,mat,n=64):
    rings([circ(r,z,n) for r,z in spec],mat,True)
def mount(ob,par,p):
    ob.parent=par;ob.location=bl(p);return ob

def material(name,tint,strength):
    m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*tint,1);bs=m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*tint,1);bs.inputs['Emission Color'].default_value=(*tint,1)
    d=bs.inputs['Emission Strength'].driver_add('default_value').driver
    d.expression=f'{strength}*min(1,max(0,(frame-{SEAL})/13))'
    return m
for n,col,k in [('SurveyContour',(.91,.22,.025),1.3),('SurveyTrace',(1.,.33,.029),3.5),('SurveyBeacon',(1.,.64,.19),5.),('SurveyLens',(.72,.16,.015),1.4)]:material(n,col,k)
for name,tint,metal,rough in [('ExtractorEnamel',(.82,.836,.80),.30,.33),('CautionYellow',(.94,.62,.018),.22,.39),('CautionBlack',(.022,.026,.025),.32,.39)]:
    finish=bpy.data.materials.new(name);finish.diffuse_color=(*tint,1);finish.use_nodes=True;bs=finish.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*tint,1);bs.inputs['Metallic'].default_value=metal;bs.inputs['Roughness'].default_value=rough
mist=bpy.data.materials.new('ExhaustMist');mist.use_nodes=True;nt=mist.node_tree;nt.nodes.remove(nt.nodes.get('Principled BSDF'))
vol=nt.nodes.new('ShaderNodeVolumePrincipled');vol.inputs['Color'].default_value=(.41,.43,.44,1);nt.links.new(vol.outputs[0],nt.nodes['Material Output'].inputs['Volume'])
coord=nt.nodes.new('ShaderNodeTexCoord');sep=nt.nodes.new('ShaderNodeSeparateXYZ');nt.links.new(coord.outputs['Generated'],sep.inputs[0])
noise=nt.nodes.new('ShaderNodeTexNoise');noise.noise_dimensions='4D';noise.inputs['Scale'].default_value=4;nt.links.new(coord.outputs['Generated'],noise.inputs['Vector'])
noise.inputs['W'].driver_add('default_value').driver.expression='frame*.018'
fade=nt.nodes.new('ShaderNodeMath');fade.operation='SUBTRACT';fade.inputs[0].default_value=1;nt.links.new(sep.outputs['Z'],fade.inputs[1])
mul=nt.nodes.new('ShaderNodeMath');mul.operation='MULTIPLY';nt.links.new(fade.outputs[0],mul.inputs[0]);nt.links.new(noise.outputs['Fac'],mul.inputs[1])
gain=nt.nodes.new('ShaderNodeMath');gain.operation='MULTIPLY';nt.links.new(mul.outputs[0],gain.inputs[0]);gain.inputs[1].driver_add('default_value').driver.expression=f'.28*min(1,max(0,(frame-{STEP})/25))';nt.links.new(gain.outputs[0],vol.inputs['Density'])
# A thick rolled lip, dark throat, six captive bolts, concentric wire guard and a removable collar.
g=Surface();shell([(.119,-.29),(.172,-.205),(.216,-.097),(.217,-.023),(.205,.007),(.183,.011),(.180,-.024),(.186,-.132),(.12,-.247)],'Graphite')
shell([(.178,-.167),(.208,-.114),(.224,-.072),(.224,-.040),(.214,-.035),(.202,-.093)],'Steel',12)
shell([(.209,-.031),(.217,-.017),(.211,.006),(.201,.014),(.192,.011),(.192,-.002)],'Steel')
for r in (.062,.114,.164):
    pts=circ(r,.013);line(pts+[pts[0]],.0027,'Steel')
for k in range(4):
    a=tau*k/4+.35
    cyl((.028*cos(a),.028*sin(a),.016),(.197*cos(a+.09),.197*sin(a+.09),.007),.0038,'Graphite')
for k in range(6):
    a=tau*k/6+.16;x=.204*cos(a);y=.204*sin(a);cyl((x,y,.008),(x,y,.016),.008,'Chrome',6)
cyl((0,0,-.152),(0,0,-.143),.174,'Graphite',56)
for i in range(-4,5):
    x=i*.035;h=(.165**2-x*x)**.5;cyl((x,-h,-.132),(x,h,-.132),.0035,'Steel')
# Rolled enamel cowl: the brow reaches farther out than the lower edge. The impeller and guard remain exposed.
def lip(a):
    return .022+.034*((1.-sin(a))*.5)**1.6
def cowl_row(r,z,brow,facets=96):
    pts=[]
    for i in range(facets):
        a=tau*i/facets
        # Four shallow pressed flats run into a circular outlet.
        rad=r*(1.+.019*cos(4*a)*max(0.,min(1.,(-z+.015)/.15)))
        pts.append(V((rad*cos(a),rad*sin(a),z+brow*lip(a))))
    return pts
shape=[(.182,-.180,0),(.199,-.137,0),(.230,-.082,.18),(.246,-.033,.48),(.250,-.008,.86),(.247,.0005,1.),(.236,.0022,1.),(.203,.0055,1.)]
rings([cowl_row(r,z,brow) for r,z,brow in shape],'ExtractorEnamel')
rings([cowl_row(.203,.0055,1.),cowl_row(.194,.001,1.),cowl_row(.188,-.006,.88),cowl_row(.188,-.032,.35)],'Graphite')
# Diagonal paint follows the actual turned lip. The black-to-yellow transitions run continuously around the rim.
def marking(a,r,z):return V((r*cos(a),r*sin(a),lip(a)+z))
stripes=24;subdivisions=8
for i in range(stripes*subdivisions):
    lo=tau*i/(stripes*subdivisions);hi=tau*(i+1)/(stripes*subdivisions)
    m='CautionYellow' if i%subdivisions<5 else 'CautionBlack'
    g.face([marking(lo,.222,.00480),marking(hi,.222,.00480),marking(hi+.046,.208,.0062),marking(lo+.046,.208,.0062)],m)
# Three captive screws sit on the outer shoulder, clear of the striped rim and wire guard.
for k in range(3):
    a=tau*k/3+.24;r=.236
    cyl((r*cos(a),r*sin(a),lip(a)-.0005),(r*cos(a),r*sin(a),lip(a)+.003),.0045,'Chrome',8)
duct=g.build('ExhaustDuct',.0011)
g=Surface()
for j in range(5):
    a=tau*j/5+.20
    def blade(r,t,z):return V((r*cos(a+t),r*sin(a+t),z))
    sections=[]
    for r,lead,chord,twist in [(.036,0,.85,.009),(.068,.075,.80,.013),(.119,.18,.64,.016),(.158,.33,.53,.012),(.173,.41,.39,.008)]:
        sections.append([blade(r,lead+chord*f,twist*(1-2*f)+.004*sin(pi*f)) for f in (0,.16,.54,1)])
    for x,y in zip(sections,sections[1:]):
        for k in range(3):
            p=[x[k],y[k],y[k+1],x[k+1]];g.face(p,'Steel' if k==0 else 'Graphite');g.face([v-V((0,0,.004)) for v in reversed(p)],'Graphite')
        for k in (0,-1):g.face([x[k],x[k]-V((0,0,.004)),y[k]-V((0,0,.004)),y[k]],'Steel')
cyl((0,0,-.015),(0,0,.022),.049,'Steel',48);cyl((0,0,.019),(0,0,.030),.031,'Graphite',32)
cyl((.022,0,.030),(.022,0,.031),.004,'Stripe');rotor=g.build('ExhaustImpeller',.0006)
g=Surface();rows=[circ(r,z,48) for r,z in ((.139,.01),(.204,.23),(.255,.58),(.342,1.04),(.382,1.47))];rings(rows,'ExhaustMist');g.face(rows[0][::-1],'ExhaustMist');g.face(rows[-1],'ExhaustMist');plume=g.build('ExhaustWake');plume.display_type='WIRE'
for idx,side in enumerate(('Port','Starboard')):
    def instance(ob):
        if idx==0:return ob
        c=ob.copy();c.animation_data_clear();scene.collection.objects.link(c);return c
    h=instance(duct);h.name='Exhaust duct '+side;mount(h,cab,((2*idx-1)*OUTLET[0],*OUTLET[1:]));h.rotation_euler.x=math.radians(DUCT_TILT)
    wheel=instance(rotor);wheel.name='Impeller '+side;mount(wheel,h,(0,0,-.047));wheel.rotation_euler.z=0
    for f in range(648,986,2):
        wheel.rotation_euler.z=-tau*(phase(f)+idx*.17);wheel.keyframe_insert(data_path='rotation_euler',index=2,frame=f)
    wake=instance(plume);wake.name='Wake '+side;mount(wake,h,(0,0,.018))
# Cantilever the optic from the starboard console, forward of the pilot's glove.
g=Surface()
line([(.204,.055,-.041),(.171,.053,-.044),(.109,.025,-.050),(.030,.004,-.031),(0,0,-.020)],.018,'Steel',12)
line([(.205,.056,-.110),(.158,.055,-.104),(.065,.008,-.058),(0,0,-.034)],.009,'Graphite')
shell([(.054,-.046),(.080,-.028),(.076,-.005),(.067,.001),(.053,-.008)],'Graphite',8)
shell([(.067,-.012),(.075,-.009),(.071,-.002),(.060,-.002)],'Steel',24)
cyl((0,0,-.006),(0,0,-.004),.054,'SurveyLens',36)
for a in (0,2.1,4.2):cyl((.065*cos(a),.065*sin(a),-.006),(.065*cos(a),.065*sin(a),.0004),.003,'Chrome',8)
emitter=g.build('RouteProjector',.0008);mount(emitter,cab,PROJECTOR)
# Survey contours follow an eroded cross-section. The route passes two cross-drifts and terminates at the gate.
g=Surface()
for j in range(5):
    pts=[]
    for i in range(57):
        a=tau*i/56;f=1.-.108*j
        rough=1.+.115*sin(3*a+.49*j)+.074*cos(5*a-.28*j)+.044*sin(8*a+.15*j)
        x=-.008*j+.181*f*rough*cos(a);y=.070*f*rough*sin(a)+.003*j
        z=.051+j*.020+.027*cos(a)+.40*y+.003*sin(3*a+.8*j)
        pts.append((x,y,z))
    # Leave a break across the survey fault, with separate contours on the far bank.
    br=14+j*2
    line(pts[:br],.0014,'SurveyContour',7);line(pts[br+4:],.0014,'SurveyContour',7)
for j in range(3):
    pts=[]
    for i in range(22):
        a=-1.45+i*.125
        pts.append((.125+.037*cos(a)-.004*j,.010+.049*sin(a),.076+.016*j+.028*sin(a)-.011*cos(2*a)))
    line(pts,.0013,'SurveyContour')
# Gate station pictogram, two uprights and an illuminated lintel above the destination.
x,y,z=PATH[-1]
line([(x-.011,y,z+.015),(x-.011,y,z+.033),(x-.007,y,z+.038),(x+.009,y,z+.038),(x+.012,y,z+.032),(x+.012,y,z+.015)],.0022,'SurveyTrace')
line(PATH,.0034,'SurveyTrace',9)
for i,side in [(2,-1),(5,1)]:
    x,y,z=PATH[i];line([(x,y,z),(x+side*.014,y+.012,z+.012),(x+side*.048,y+.019,z+.012)],.0017,'SurveyContour')
for i in (0,-1):
    x,y,z=PATH[i];r=.009 if i==0 else .012
    pts=[(x+r*cos(a*pi/2),y,z+r*sin(a*pi/2)) for a in range(5)];line(pts,.0019,'SurveyTrace')
for i in range(6):
    x=-.151+i*.062;line([(x,-.078,.036),(x,-.078,.040 if i%2 else .044)],.0012,'SurveyContour')
holo=g.build('KilnGateSurvey');mount(holo,emitter,(0,0,0))
g=Surface();rings([circ(.001,-.010,8),circ(.008,0,8),circ(.001,.012,8)],'SurveyBeacon');dot=g.build('SurveyFix');mount(dot,emitter,marker(820))
for f in range(648,986,2):
    dot.location=bl(marker(f));dot.keyframe_insert(data_path='location',frame=f)
for o in (holo,dot):
    for f,hide in [(648,True),(801,True),(802,False)]:
        o.hide_render=hide;o.keyframe_insert(data_path='hide_render',frame=f)
# Tint both glass laminations in the editable master as well as in Unreal.
for name,color,alpha,r in [('Windshield',(.114,.159,.160),.235,.115),('GlassInner',(.105,.133,.139),.065,.13)]:
    m=bpy.data.materials[name];m.diffuse_color=(*color,alpha);bs=m.node_tree.nodes.get('Principled BSDF')
    for key,val in [('Base Color',(*color,1)),('Alpha',alpha),('Roughness',r)]:bs.inputs[key].default_value=val
scene.timeline_markers.new('Kiln Gate survey resolves',frame=SEAL);scene.timeline_markers.new('Extractor load rises',frame=STEP)
scene.frame_set(853);bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'EX47E_Survey.blend'),compress=True)
print('SURVEY ASSEMBLY',len(pipes),'standpipes retired;',len(scene.objects),'objects')
