"""Blender. Refabricate only the four benchmark mesh assets. Logical coordinates in metres, south faces the camera."""
import bpy
from pathlib import Path
from math import sin,cos,pi
from mathutils import Vector
from collections import defaultdict

HERE=Path(__file__).resolve().parent
PAN=HERE.parents[2]
OUT=HERE/'Source'
OUT.mkdir(exist_ok=True)
source=PAN.parent/'Source'
TAU=2*pi


class Fabrication:
    def __init__(self):
        self.v=[]; self.faces=[]; self.names=[]; self.primary=[]; self.coating=[]
    def face(self, points, material, wear=None):
        xyz=[Vector(p) for p in points]
        n=(xyz[1]-xyz[0]).cross(xyz[2]-xyz[0])
        axis=max(range(3),key=lambda j:abs(n[j]))
        i,j=((1,2),(0,2),(0,1))[axis]
        uv=[(p[i]*.5,p[j]*.5) for p in xyz]
        if wear is None: wear=[(.5,.5)]*len(points)
        start=len(self.v)
        self.v.extend((p.x,-p.y,p.z) for p in reversed(xyz))
        self.faces.append(tuple(range(start,start+len(points))))
        self.names.append(material);self.primary.extend(reversed(uv));self.coating.extend(reversed(wear))
    def quad(self,a,b,c,d,material):
        self.face([a,b,c,d],material)
    def combine(self, obj):
        if not self.faces:return
        mesh=bpy.data.meshes.new('Rebuilt assembly');mesh.from_pydata(self.v,[],self.faces);mesh.update()
        ns=list(dict.fromkeys(self.names))
        for name in ns: mesh.materials.append(bpy.data.materials.get(name) or bpy.data.materials.new(name))
        mesh.polygons.foreach_set('material_index',[ns.index(n) for n in self.names])
        for name,data in [(obj.data.uv_layers[0].name,self.primary),('CoatingChart',self.coating)]:
            layer=mesh.uv_layers.new(name=name);layer.data.foreach_set('uv',[v for p in data for v in p])
        addition=bpy.data.objects.new('Fabricated surfaces',mesh);bpy.context.collection.objects.link(addition)
        bpy.ops.object.select_all(action='DESELECT');addition.select_set(True);obj.select_set(True)
        bpy.context.view_layer.objects.active=obj;bpy.ops.object.join()


def hexhead(g,point,axis,size):
    p=Vector(point);n=Vector(axis).normalized();u=n.cross(Vector((0,0,1)) if abs(n.z)<.9 else Vector((0,1,0))).normalized();v=n.cross(u)
    rims=[[p+n*h+(cos(i*pi/3)*u+sin(i*pi/3)*v)*r for i in range(6)] for h,r in [(0,size),(.33*size,size),(.48*size,.81*size)]]
    for lo,hi in zip(rims,rims[1:]):
        for i in range(6):g.quad(lo[i],lo[(i+1)%6],hi[(i+1)%6],hi[i],'BoltSteel')
    g.face(rims[-1],'BoltSteel')


def annular_panel(g,lo,hi,r0,r1,ang0,ang1,finish):
    # Three formed edges: dark underlap, turned lip and the face of the replacement sheet.
    def vertex(u,v,offset):
        a=ang0+(ang1-ang0)*u;z=lo+(hi-lo)*v;r=r0+(r1-r0)*v+offset
        return (r*cos(a),r*sin(a),z)
    count=6
    for k in range(count):
        u=k/count;v=(k+1)/count
        g.face([vertex(u,0,.10),vertex(v,0,.10),vertex(v,1,.10),vertex(u,1,.10)],finish,[(u,0),(v,0),(v,1),(u,1)])
        arc=(ang1-ang0)*(r0+r1)*.25
        unwrapped=lambda k,h:((ang0*(r0+r1)*.25+k*arc)+.113*int(lo), h*.5)
        # face() stores the winding reversed.
        g.primary[-4:]=[unwrapped(u,hi),unwrapped(v,hi),unwrapped(v,lo),unwrapped(u,lo)]
        for y,dy in [(0,-.009),(1,.009)]:
            pts=[vertex(u,y,.10),vertex(v,y,.10),vertex(v,y+dy,.026),vertex(u,y+dy,.026)]
            g.face(pts if y else pts[::-1],'JointSteel')
    for u in [0,1]:
        su=(-.003 if u==0 else .003)
        pts=[vertex(u,0,.10),vertex(u,1,.10),vertex(u+su,1,.026),vertex(u+su,0,.026)]
        g.face(pts if u else pts[::-1],'JointSteel')
    if hi-lo>2.:
        for u in (.08,.92):
            a=ang0+(ang1-ang0)*u
            for v in (.10,.90):hexhead(g,vertex(u,v,.097),(cos(a),sin(a),0),.066)


def tower(g):
    profile=[(48,15),(55,11.3),(65,8),(82,8)]
    for z in [48.55,51.55,55.12,59.60,64.0,65.15,69.25,73.5,77.8]:
        lo,hi=next((a,b) for a,b in zip(profile,profile[1:]) if a[0]<=z<b[0])
        end=min(hi[0]-.05,next(n for n in [51.48,54.92,59.52,63.92,64.94,69.18,73.43,77.73,81.72] if n>z))
        r=lambda h:lo[1]+(hi[1]-lo[1])*(h-lo[0])/(hi[0]-lo[0])
        for k in range(16):
            a=k*TAU/16+pi/16
            newer=(k==9 and 55<z<65) or (k==11 and 68<z<78) or (k==4 and z<52)
            m='ReplacedPlate' if newer else ('DarkPlate' if (k+round(z))%7==0 else 'TankPlate')
            annular_panel(g,z,end,r(z),r(end),a+.002,a+TAU/16-.002,m)
    # A gasketed inspection hatch sits on a shell course reached from the 53.8 m gallery.
    a=-2.18
    for off,w,h,m in [(.13,.145,1.9,'Gasket'),(.20,.132,1.72,'AccessLid')]:
        z=55.1
        def radius(zz):return 11.3-.33*(zz-55)+off
        annular_panel(g,z,z+h,radius(z),radius(z+h),a-w,a+w,m)

    # A folded hinge strap and a cam dog occupy opposite sides of the inspection door.
    for z in (55.45,56.37):
        for ang,width,m in ((a-.116,.031,'JointSteel'),(a+.111,.018,'BoltSteel')):
            annular_panel(g,z,z+.18,11.3-.33*(z-55)+.28,11.3-.33*(z+.18-55)+.28,ang-width,ang+width,m)
    # A short bolted doubler bridges one old seam below the top gallery.
    annular_panel(g,70.0,71.55,8.18,8.18,-2.39,-2.16,'DarkPlate')


def warehouse(g):
    for bay,x in enumerate((-13.4,-4.6,4.2,13.0)):
        back=5.7 if x<0 else 4.1;peak=14.1 if x<0 else 12.5
        def height(y):return 8.7+(peak-8.7)*(y+7.7)/(back+7.7)
        for run in range(7):
            for course,(yl,yh) in enumerate([(-7.68,-4.12),(-4.17,-.91),(-.96,back-.03)]):
                xl=x-4.12+run*1.17+.03;xr=xl+1.10
                # Staggered laps on a few newer bays keep the repaired area legible from the train.
                if run in (2,3,4) and bay==2:
                    if course==0:yh+=.48
                    elif course==1:yl+=.48
                mat='RoofRepair' if (bay,run,course) in ((2,2,0),(2,3,0),(2,4,0),(2,3,1),(0,5,1),(1,1,2)) else ('OldRoof' if (bay+run)%4 else 'DarkRoof')
                def p(xp,yp,dz):return (xp,yp,height(yp)+dz)
                g.face([p(xl,yl,.075),p(xr,yl,.075),p(xr,yh,.045),p(xl,yh,.045)],mat,[(0,0),(1,0),(1,1),(0,1)])
                g.quad(p(xl,yl,.023),p(xr,yl,.023),p(xr,yl,.075),p(xl,yl,.075),'JointSteel')
        # Formed sill cover and the compression frame just forward of the existing recessed glazing.
        for dx in [-3.72,3.72]:
            xj=x+dx
            def reveal(z,y,w):return (xj+w,y,z)
            g.quad(reveal(2.90,-5.7,-.065),reveal(7.64,-5.7,-.065),reveal(7.64,-2.,-.065),reveal(2.90,-2.,-.065),'WindowReveal')
            g.quad(reveal(2.90,-2.,.065),reveal(7.64,-2.,.065),reveal(7.64,-5.7,.065),reveal(2.90,-5.7,.065),'WindowReveal')
        g.quad((x-3.8,-7.14,3.21),(x+3.8,-7.14,3.21),(x+3.8,-4.0,3.27),(x-3.8,-4.,3.27),'Sill')
    # Repair cuffs and gusseted anchor saddles follow the existing three live service mains.
    for zz,r in [(-1.9,.58),(-2.92,.34),(-3.94,.22)]:
        for x in (-13.6,3.,12.4):
            for k in range(18):
                a=k*TAU/18;b=(k+1)*TAU/18
                def p(dx,t,rad):return x+dx,-10.14+rad*cos(t),zz+rad*sin(t)
                g.quad(p(-.31,b,r+.045),p(.31,b,r+.045),p(.31,a,r+.045),p(-.31,a,r+.045),'Sleeve')
            for dx in (-.18,.18):hexhead(g,(x+dx,-10.14-r-.047,zz),(0,-1,0),.075)
    for x,y,r in [(-13,11.4,2.58),(-5.5,12.6,2.15)]:
        # Flashing where the pipe penetrates the roof rather than a detached floating plinth.
        for k in range(36):
            a=k*TAU/36;b=(k+1)*TAU/36
            def ring(t,rad,z):return (x+rad*cos(t),y+rad*sin(t),z)
            g.quad(ring(a,r+.03,9.5),ring(b,r+.03,9.5),ring(b,r+.43,8.45),ring(a,r+.43,8.45),'Flashing')


def correct_normals(obj):
    mesh=obj.data
    # Average only near-tangent normals at coincident corners. Leave fold lines, jambs and seal lips hard.
    groups=defaultdict(list)
    for p in mesh.polygons:
        for vi in p.vertices:
            pos=tuple(round(v,4) for v in mesh.vertices[vi].co)
            groups[(pos,p.material_index)].append(p.normal.copy())
    corner=[None]*len(mesh.loops)
    for p in mesh.polygons:
        for li in p.loop_indices:
            v=mesh.vertices[mesh.loops[li].vertex_index].co
            adj=groups[(tuple(round(c,4) for c in v),p.material_index)]
            total=sum((n for n in adj if n.dot(p.normal)>.956),Vector((0.,0.,0.)))
            corner[li]=total.normalized() if total.length_squared else p.normal.copy()
        p.use_smooth=True
    mesh.normals_split_custom_set(corner)


def build(filename,origin,details=None):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(origin/(filename+'.fbx')))
    obj=next(o for o in bpy.context.selected_objects if o.type=='MESH')
    mesh=obj.data
    chart=mesh.uv_layers.new(name='CoatingChart')
    # A neutral coating sample for the original uncharted construction.
    chart.data.foreach_set('uv',[.5,.5]*len(chart.data))
    def material(label):
        if label not in mesh.materials:mesh.materials.append(bpy.data.materials.new(label))
        return mesh.materials.find(label)
    if filename in ['SM_NightCar','SM_NightCarMetalwork']:
        for p in mesh.polygons:
            slot=mesh.materials[p.material_index].name
            x,y,z=p.center;xabs=abs(x)
            name=None
            if filename=='SM_NightCarMetalwork':
                if slot=='Edge': name='RunningGear' if z<0 else ('SealTrim' if z<2.26 else 'DripRail')
                if slot=='Graphite':name='DoorInfill' if abs(y)>1.40 and z<2.43 else ('CrownSheet' if z>2.43 else 'Chassis')
                if slot=='Carbon':name='Gasket'
            elif slot=='TrainNickel' and abs(y)>1.3 and .65<z<2.25:name='SealTrim'
            elif slot=='RailSkirt':name='Chassis' if z<0 else 'Gasket'
            if name:p.material_index=material(name)
    if details:
        g=Fabrication();details(g);g.combine(obj)
    correct_normals(obj)
    obj.name=filename+'_Benchmark'
    bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj
    bpy.ops.export_scene.fbx(filepath=str(OUT/(obj.name+'.fbx')),use_selection=True,object_types={'MESH'},bake_anim=False,axis_forward='-Y',axis_up='Z',mesh_smooth_type='FACE',use_tspace=False)
    print('FABRICATED',obj.name,len(obj.data.polygons))


build('SM_DraftSeparator',PAN/'Source',tower)
build('SM_UpperCondenser',PAN/'Source',warehouse)
build('SM_NightCar',source)
build('SM_NightCarMetalwork',source)
