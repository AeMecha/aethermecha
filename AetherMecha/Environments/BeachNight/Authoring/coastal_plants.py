"""Build opaque leaf geometry and forked salt-pruned stems for the three dune foliage types."""
from pathlib import Path
from math import pi, sin, cos, radians, sqrt
from random import Random
import bpy
from mathutils import Vector

src=Path(__file__).resolve().parents[1]/'Source'
bpy.ops.wm.read_factory_settings(use_empty=True)
up=Vector((0,0,1))

class Plant:
    def __init__(self,seed):
        self.r=Random(seed);self.vertices=[];self.faces=[];self.colors=[]
    def add(self,points,faces,material,value):
        start=len(self.vertices);self.vertices.extend(points)
        self.faces.extend(tuple(start+i for i in face) for face in faces)
        self.colors.extend([(material,value,max(0,min(1,p.z/165)),1.) for p in points])
    def stem(self,start,end,r1,r2):
        axis=(end-start).normalized()
        side=axis.cross(Vector((0,1,0))).normalized()
        other=axis.cross(side)
        dirs=[side*cos(i*2*pi/5)+other*sin(i*2*pi/5) for i in range(5)]
        points=[p+r*d for p,r in ((start,r1),(end,r2)) for d in dirs]
        self.add(points,[(i,(i+1)%5,(i+1)%5+5,i+5) for i in range(5)],.07,self.r.uniform(.3,.75))
    def leaf(self,base,azimuth,length,breadth,pitch):
        forward=Vector((cos(azimuth)*cos(pitch),sin(azimuth)*cos(pitch),sin(pitch)))
        side=Vector((-sin(azimuth),cos(azimuth),self.r.uniform(-.32,.32)))
        pts=[base]
        for t,half in ((.24,.78),(.58,1.),(.81,.74)):
            mid=base+length*t*forward+up*(sin(t*pi)*length*.12)
            pts.extend((mid-side*half*breadth,mid+up*(breadth*.16),mid+side*half*breadth))
        pts.append(base+forward*length-up*(length*.13))
        self.add(pts,[(0,1,2),(0,2,3),(1,4,5,2),(2,5,6,3),(4,7,8,5),(5,8,9,6),(7,10,8),(8,10,9)],.60,self.r.uniform(.24,.98))
    def woody(self,broad):
        r=self.r
        for j in range(7 if broad else 8):
            a=2*pi*(j+r.uniform(-.31,.31))/8;h=r.uniform(61,107) if broad else r.uniform(90,145)
            reach=r.uniform(29,70) if broad else r.uniform(24,60)
            start=Vector((r.uniform(-10,10),r.uniform(-9,9),-2))
            mid=Vector((reach*.32*cos(a),reach*.32*sin(a),h*.33));hub=Vector((reach*cos(a),reach*sin(a),h*.72))
            self.stem(start,mid,3.7,2.3);self.stem(mid,hub,2.3,1.15)
            for k in range(7):
                angle=a+r.uniform(-1.55,1.55);dist=r.uniform(15,47)
                tip=hub+Vector((dist*cos(angle),dist*sin(angle),r.uniform(6,35)))
                self.stem(hub,tip,1.2,.42)
                for l in range(5):
                    az=r.uniform(0,2*pi);end=tip+Vector((15*cos(az),15*sin(az),r.uniform(7,30)))
                    branch=tip.lerp(end,.54)
                    self.stem(tip,end,.49,.16)
                    for m in range(6):
                        p=branch.lerp(end,r.random()*1.6-.5)
                        flow=az+m*2.40+r.uniform(-.55,.55)
                        self.leaf(p,flow,r.uniform(11,23) if broad else r.uniform(8,15),r.uniform(4.5,9.3) if broad else r.uniform(2.1,4.2),r.uniform(-.65,.93))
    def palm(self):
        r=self.r
        for crown in range(3):
            origin=Vector((r.uniform(-22,22),r.uniform(-20,20),0))
            hub=origin+Vector((r.uniform(-9,9),r.uniform(-10,10),r.uniform(18,43)));self.stem(origin,hub,3.9,3.1)
            for i in range(12):
                a=2*pi*(i+r.random()*.5)/12
                forward=Vector((cos(a),sin(a),0));side=Vector((-sin(a),cos(a),0))
                slope=r.uniform(.24,1.23);axis=forward*cos(slope)+up*sin(slope)
                length=r.uniform(30,56);palm=hub+axis*r.uniform(23,47)
                self.stem(hub,palm,1.05,.63)
                span=r.uniform(.96,1.35);slices=r.randint(17,25)
                for j in range(slices):
                    al=-span+2*span*j/slices;ar=al+2*span/slices;m=(al+ar)*.5
                    def ray(th):return axis*cos(th)+side*sin(th)
                    l=length*(1-.27*abs(m/span))*r.uniform(.95,1.04)
                    fold=up*(l*.043)
                    # Accordion-folded, split blades share a pleated fan at the base.
                    pts=[palm,palm+ray(al)*(.52*l),palm+ray(m)*(.60*l)+fold,palm+ray(ar)*(.52*l),
                         palm+ray(m-.017)*(.86*l)-up*(.065*l),palm+ray(m+.017)*(.86*l)-up*(.067*l),
                         palm+ray(m)*l-up*(.13*l)]
                    self.add(pts,[(0,1,2),(0,2,3),(1,4,2),(2,5,3),(4,6,2),(2,6,5)],.96,r.uniform(.31,.92))
    def grass(self):
        r=self.r
        for i in range(92):
            a=r.random()*2*pi
            rad=r.uniform(0,24);foot=Vector((rad*cos(a),rad*sin(a),-.9))
            h=r.uniform(14,65);bend=r.uniform(6,33)
            axis=Vector((cos(a),sin(a),0));cross=Vector((-sin(a),cos(a),0))
            mid=foot+axis*bend*.23+up*h*.53
            end=foot+axis*bend+up*h
            w=r.uniform(.4,1.25)
            self.add([foot-cross*w,foot+cross*w,mid-cross*.67*w,mid+cross*.67*w,end],[(0,1,3,2),(2,3,4)],.93,r.uniform(.15,.91))
        for i in range(13):
            a=r.uniform(0,2*pi);foot=Vector((r.uniform(-20,20),r.uniform(-20,20),0))
            axis=Vector((cos(a),sin(a),0));h=r.uniform(56,102)
            mid=foot+up*(h*.68)+axis*6;tip=foot+up*h+axis*r.uniform(12,24)
            self.stem(foot,mid,.43,.32);self.stem(mid,tip,.34,.14)
            for j in range(r.randint(5,9)):
                t=r.uniform(.26,.99);start=mid.lerp(tip,t)
                out=Vector((cos(a+j*2.4),sin(a+j*2.4),0))
                end=start+out*r.uniform(1.6,4.6)-up*r.uniform(.8,3)
                w=Vector((-out.y,out.x,0))*.8
                self.add([start,end+w,end+up*.58,end-w,end+out*1.3-up*2.6],[(0,1,2),(0,2,3),(1,4,2),(2,4,3)],.24,r.uniform(.65,.99))
    def heath(self):
        r=self.r
        for i in range(28):
            a=r.uniform(0,2*pi);h=r.uniform(11,39);reach=r.uniform(9,35)
            base=Vector((r.uniform(-10,10),r.uniform(-10,10),-1))
            top=base+Vector((cos(a)*reach,sin(a)*reach,h))
            self.stem(base,top,.64,.21)
            for j in range(7):
                az=a+j*2.4
                start=base.lerp(top,.32+.094*j)
                end=start+Vector((cos(az)*8,sin(az)*8,3.8))
                self.stem(start,end,.27,.11)
                for k in range(4):
                    self.leaf(start.lerp(end,k/3),az+k*2.3,r.uniform(3.3,7.1),r.uniform(.95,2.4),r.uniform(.12,.85))
    def save(self,name):
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata([tuple(p/100) for p in self.vertices],[],self.faces)
        mesh.update()
        attr=mesh.color_attributes.new(name='CoastalTones',type='FLOAT_COLOR',domain='POINT')
        from array import array
        attr.data.foreach_set('color',array('f',(s for c in self.colors for s in c)))
        mesh.color_attributes.active_color=attr
        obj=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(obj)
        bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj
        bpy.ops.export_scene.fbx(filepath=str(src/(name+'.fbx')),use_selection=True,object_types={'MESH'},axis_forward='-Y',axis_up='Z',colors_type='LINEAR',bake_anim=False,mesh_smooth_type='FACE')
        print('COASTAL_MESH',name,len(self.faces))

for i,name in enumerate(('SeaGrape','SilverButtonwood','BeachHeather','SeededOats')):
    plant=Plant(6283+i*17)
    if name=='SeededOats':plant.grass()
    elif name=='BeachHeather':plant.heath()
    else:plant.woody(i==0)
    plant.save('SM_'+name)
