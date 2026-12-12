"""Model the far-bore creature from the supplied left-hand figure. Local +Y faces Spyder."""
import bpy,numpy as np,sys,math,random
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from math import sin,cos,pi
src=Path(__file__).resolve().parents[1]/'Source';inter=Path(sys.argv[-1]);rng=random.Random(9417)
bpy.ops.wm.read_factory_settings(use_empty=True)
class Part:
    def __init__(self,name):self.name=name;self.v=[];self.f=[];self.mat=[];self.eye_uv={}
    def geo(self,verts,faces,m):
        off=len(self.v);self.v.extend(verts);self.f.extend([[off+i for i in face] for face in faces]);self.mat.extend([m]*len(faces))
    def sculpt(self,file,m):
        a=np.load(inter/(file+'.npz'));v=a['vertices'];f=a['faces']
        vol=np.sum(np.einsum('ij,ij->i',v[f[:,0]],np.cross(v[f[:,1]],v[f[:,2]])))
        if vol<0:f=f[:,::-1]
        self.geo(v.tolist(),f.tolist(),m);return BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
    def orb(self,c,r,m,n=24,k=12):
        v=[];f=[]
        for j in range(k+1):
            ang=-pi/2+.003+(pi-.006)*j/k
            for i in range(n):
                th=2*pi*i/n;v.append((c[0]+r[0]*cos(ang)*cos(th),c[1]+r[1]*cos(ang)*sin(th),c[2]+r[2]*sin(ang)))
        for j in range(k):
            for i in range(n):
                a=j*n+i;b=j*n+(i+1)%n;f.append((a,b,b+n,a+n))
        self.geo(v,f,m)
    def rope(self,points,radii,m,sides=10,steps=4):
        p=np.array(points,dtype=float);rs=np.broadcast_to(radii,len(p));pts=[];rr=[]
        for i in range(len(p)-1):
            a,b,c,d=p[max(0,i-1)],p[i],p[i+1],p[min(len(p)-1,i+2)]
            for j in range(steps):
                t=j/steps;pts.append(.5*(2*b+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3));rr.append(rs[i]*(1-t)+rs[i+1]*t)
        pts.append(p[-1]);rr.append(rs[-1]);v=[];f=[];last=None
        for i,center in enumerate(pts):
            axis=Vector(pts[min(len(pts)-1,i+1)]-pts[max(0,i-1)]).normalized()
            n=(last-axis*last.dot(axis)).normalized() if last is not None else axis.cross(Vector((0,0,1)) if abs(axis.z)<.91 else Vector((1,0,0))).normalized()
            b=axis.cross(n);last=n
            for j in range(sides):
                th=2*pi*j/sides;v.append(tuple(Vector(center)+float(rr[i])*(cos(th)*n+sin(th)*b)))
            if i:
                for j in range(sides):
                    a=(i-1)*sides+j;b0=(i-1)*sides+(j+1)%sides;f.append((a,b0,b0+sides,a+sides))
        f.append(tuple(reversed(range(sides))));f.append(tuple(range(len(v)-sides,len(v))))
        self.geo(v,f,m)
    def export(self):
        name='SM_Stalker_'+self.name;v=[(x*.01,-y*.01,z*.01) for x,y,z in self.v]
        mesh=bpy.data.meshes.new(name);mesh.from_pydata(v,[],[f[::-1] for f in self.f]);mesh.update();o=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(o)
        names=sorted(set(self.mat));ids={m:i for i,m in enumerate(names)}
        for m in names:mesh.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
        mesh.polygons.foreach_set('material_index',[ids[n] for n in self.mat]);mesh.polygons.foreach_set('use_smooth',[True]*len(self.f))
        # Spatial materials use explicit local positions. UV0 also supports manual texturing.
        uv=mesh.uv_layers.new(name='Surface');co=np.array(self.v,dtype='f');loop=np.empty(len(mesh.loops),dtype=np.int32);mesh.loops.foreach_get('vertex_index',loop)
        uvco=np.c_[co[:,0]*.033+co[:,1]*.012,co[:,2]*.033].astype('f')
        for vertex,coord in self.eye_uv.items():uvco[vertex]=coord
        uv.data.foreach_set('uv',uvco[loop].ravel())
        bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
        bpy.ops.export_scene.fbx(filepath=str(src/(name+'.fbx')),use_selection=True,bake_anim=False,add_leaf_bones=False,axis_forward='-Y',axis_up='Z',mesh_smooth_type='FACE')
        return o

head=Part('Skull');skin=head.sculpt('cranium','Ash');jaw=Part('Jaw');jaw.sculpt('mandible','Ash');body=Part('Husk');body.sculpt('husk','Hide')
sys.path.insert(0,str(Path(__file__).resolve().parent))
from jaw_film import blade,build as build_wet_edge
blade(jaw)
def onface(x,z,rel=0):
    hit=skin.ray_cast(Vector((x,45,z)),Vector((0,-1,0)),70)[0]
    return (x,(hit.y if hit else 5)+rel,z)
# Tight external vasculature and old surgical seams follow the changing cranial curvature.
for sign in (-1,1):
    for k in range(18):
        start=rng.uniform(5,14);bottom=rng.uniform(2,19);dz=rng.uniform(7,17)
        line=[onface(sign*(start+1.16*sin(j*.8+k)+1.3*j/8),bottom+j*dz/8,.035) for j in range(9)]
        head.rope(line,[.04,.11,.19,.23,.20,.17,.15,.09,.025],'Suture',6,2)
    head.rope([onface(sign*x,z,.18) for x,z in [(2,14),(5,14),(9,15.9),(12.5,16.0),(14.8,17)]],[.35,.76,.82,.68,.25],'Ash',11)
    for k in range(5):
        head.rope([(sign*(13-.45*k),2+k*.60,7.2-k),(sign*13.3,7.3+k*.43,2.5-k),(sign*(9.7-.34*k),14.1+k*.48,-4.-.6*k)],[.54,.74,.28],'Tendon',9)
    # A small convex ember set well inside the bony orbit. Polar UVs are
    # continuous across the centre so neither eye acquires a pupil or a seam.
    damaged=sign>0
    xmid=sign*(8.57 if damaged else 8.71)
    zmid=10.55 if damaged else 10.38
    radius=2.56 if damaged else 2.68
    seat=10.85 if damaged else 11.15
    vertices=[(xmid,seat+1.18,zmid)];faces=[];segments=64;rings=9
    head.eye_uv[len(head.v)]=(.5,.5)
    for ring in range(1,rings+1):
        r=ring/rings
        for k in range(segments):
            ang=2*pi*k/segments
            dx,dz=r*cos(ang),r*sin(ang)
            head.eye_uv[len(head.v)+len(vertices)]=(.5+.5*dx,.5+.5*dz)
            vertices.append((xmid+radius*dx,seat+1.18*(1-r*r)**.66,zmid+radius*dz))
            i0=1+(ring-1)*segments+k;i1=1+(ring-1)*segments+(k+1)%segments
            faces.append((0,i1,i0) if ring==1 else (i0-segments,i1-segments,i1,i0))
    head.geo(vertices,faces,'ScarEmber' if damaged else 'Ember')
    # Recessed soft tissue only behind the globe. Real bone supplies the rim.
    head.orb((xmid,8.8,zmid),(3.35,2.25,3.35),'Socket',36,18)
    for k in range(5):
        x0=sign*(1.05+2.13*k+.20*sin(3*k+sign));y=16.0-.067*x0*x0
        broken=(sign<0 and k==2) or (sign>0 and k==4)
        lean=.65*sin(3.6*k+sign);tip=-4.65 if broken else -6.20-.80*cos(k*2+sign)-.36*k
        head.rope([(x0,y,-2.65),(x0+.15*sign,y+.61,-3.85),(x0+lean,y+.93,tip)],[1.12,.94,.45 if broken else .08],'WornTooth' if broken or k%3==0 else 'Tooth',13)
        y2=16.25-.054*x0*x0
        jaw.rope([(x0,y2,-16.24),(x0-.19*sign,y2+.74,-15.0),(x0-.55*sign+lean*.3,y2+.7,-14.2+1.1*sin(k*2.5))],[.88,.62,.19 if k==1 else .06],'WornTooth' if sign>0 and k==1 else 'Tooth',12)
    for k in range(2):
        x0=sign*(10.7+2.65*k);y0=12.8-4.4*k;length=1-k*.27
        head.orb((x0,y0,-2.05),(2.25,2.74,2.6),'Gum')
        pts=[(x0,y0,-2.4),(x0+sign*1.8,y0+3.3,-4.4),(x0+sign*4.2,y0+8.5*length,-9.7*length),
             (x0+sign*5.4,y0+14.4*length,-16*length),(x0+sign*3.25,y0+18.6*length,-22.1*length),(x0+sign*.80,y0+19.5*length,-26.0*length)]
        # Extensible blades are animated separately from their fixed ferrules.
        for j in range(3):
            f=j/4;pos=Vector(pts[0]).lerp(Vector(pts[1]),f)
            head.orb(pos,(1.88-j*.10,1.67-j*.10,.38),'Ferrule',18,7)
    if sign<0:
        for n in range(4):
            head.rope([(-14.,5.4+n*.5,4.2+n*.22),(-12.9,10.2+n*.34,1.4+n*.20),(-10.9,13.4,-1.2+n*.35)],[.25,.43,.23],'Gum' if n==0 else 'Tendon',12)
    if sign<0:
        # Interrupted ridges around the socket. The mobile inner edge is a separate membrane.
        for k in range(8):
            ang=2*pi*k/8
            chain=[(-10.7+(2.2+.34*j)*cos(ang+.10*j),12.8+(1.9+.31*j)*sin(ang+.10*j),-2.75+.42*j+.15*cos(ang)) for j in range(4)]
            head.rope(chain,[.18,.30,.26,.08],'Gingiva',10,4)
    jaw.rope([(sign*12,0,-8),(sign*11.5,6,-13),(sign*7,13,-16),(sign*1.1,15,-16.1)],[1.38,1.51,1.5,1.7],'Gum',12)
# Deep continuous throat behind the open jaws, tongue bed and an exposed upper palate.
head.orb((0,1.9,-7.9),(10.9,6.1,10.0),'Throat')
head.orb((0,7,-3.2),(10.8,7.6,2.7),'Gum')
jaw.orb((.45,8.8,-15.0),(7.5,7.1,2.05),'Tongue')
for i in range(7):
    z=-4.6-i*1.1
    head.rope([(-7.8,6.1,z),(0,8.7,z-.8),(7.2,6.7,z+.1)],[.13,.29,.11],'Tendon',8)
# Temple implant anchored to the skull; split cable bundle falls down the nape.
for sg in (-1,1):
    head.orb((sg*15.3,-1.6,10.8),(1.2,3.7,4.2),'Plate')
    for j in range(6):
        ang=j*pi/3;head.orb((sg*16.35,-1.6+2.9*cos(ang),10.8+3.4*sin(ang)),(.31,.48,.48),'Ferrule',12,6)
    for j in range(6 if sg<0 else 3):
        x=sg*(13.6+.50*j);head.rope([(x,1-j*.7,12),(x+sg*.8,-5-j*.7,7),(x,-12-j*.55,4),(sg*(11.5-j*.4),-15,-2-j*1.1)],[.42,.69,.61,.29],'Cable',9)
if '--skull-only' in sys.argv:
    mesh=head.export().data
    library=str(inter/'Orbit.blend');bpy.data.libraries.write(library,{mesh})
    name=mesh.name
    bpy.ops.wm.open_mainfile(filepath=str(src/'Crimstalker.blend'))
    actor=bpy.data.objects['SM_Stalker_Skull'];prior=actor.data
    with bpy.data.libraries.load(library,link=False) as (incoming,loaded):
        loaded.meshes=[name]
    revised=loaded.meshes[0]
    for i,m in enumerate(revised.materials):
        canonical=bpy.data.materials.get(m.name.split('.')[0])
        if canonical:revised.materials[i]=canonical
    actor.data=revised;bpy.data.meshes.remove(prior);revised.name=name
    from crimstalker_surface import apply
    apply({'Socket','ScarEmber','Ember'})
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(src/'Crimstalker.blend'),compress=True)
    sys.exit(0)
# Ribcage, paired clavicles, deflated abdomen and armature laced through soft tissue.
for sg in (-1,1):
    for k in range(7):
        z=120-k*3.9;w=22-max(0,k-1)*1.45
        body.rope([(sg*2.0,6.8-(k*.32),z-1),(sg*w*.52,7.8-k*.25,z+2),(sg*w,1.1-k*.7,z+2.4),(sg*(w+.6),-11,z-1.5)],[.74,1.85,1.65,.64],'Ash',12)
    body.rope([(sg*2,10,130),(sg*12,8,131),(sg*22,4,134),(sg*29,1,131)],[1.8,2.6,2.4,1.2],'Ash')
    body.rope([(sg*7,6,123),(sg*11,-1,135),(sg*8,6,144),(sg*7,15,148)],[2.9,2.8,2.,1.2],'Tendon')
    dy=9 if sg>0 else -6;el=(sg*(43 if sg>0 else 48),1+dy,83+dy);wr=(sg*(55 if sg>0 else 58),27+dy,32+dy)
    body.orb((sg*30,-.4,134),(10.6,8.7,5.6),'Plate')
    for j in range(5):
        off=j*1.4-2.8
        body.rope([(sg*(31+off),2.8,134),(sg*(38+off),2.5+dy,112),(el[0]+off,el[1]+2,el[2]+2),(wr[0]+off*.6,wr[1]+.6,wr[2]+3)],[.6,.82,.74,.31],'Cable' if j%2 else 'Tendon')
        wrist=Vector(wr);a=wrist+Vector((sg*(j-1.8)*2.3,5, -6))
        b=a+Vector((sg*(j-1.3)*.95,3.5,-5));c=b+Vector((sg*1.2,2.8,-5.6));d=c+Vector((-sg*1.9,3.4,-3.3))
        body.rope([a,b,c,d],[1.4,1.4,1.05,.72],'Hide',12)
        body.rope([d,d+Vector((-.5*sg,1.3,-1)),d+Vector((-sg*2.5,2.4,-2.8))],[.88,.61,.04],'Ferrule',12)
    for k in range(4):
        body.rope([(sg*(11+k),-7,76),(sg*(23+k),6+dy,63),(sg*(27+k),10+dy,48),(sg*(28+k),-3+dy,31)],[.71,1.17,.98,.45],'Tendon')
    for k in range(4):
        x=sg*(29+k*2.8);body.rope([(x,13+dy,8),(x,22+dy,5),(x+sg*.7,27+dy,4)],[2.2,2.1,.19],'Ferrule')
for k in range(11):
    z=79+k*4.4;body.orb((0,-26+4*sin(k*.38),z),(3.7,3.2,2.5),'Plate')
for i in range(5):
    body.rope([(-26+i*1.6,-3,132),(-15+i*1.2,-20,126),(2+i*1.8,-23,105),(13+i*1.1,-19,82)],[.98,1.11,.88,.55],'Cable')
saliva=Part('Spittle')
for a,b,c in [((-9.,15.,-5.),(-8.6,16.,-11),(-7.4,15.,-16)),((8.2,15.2,-5.5),(8.6,16,-10.8),(7.5,15.9,-16))]:
    saliva.rope([a,b,c],[.37,.17,.25],'Spit',10,8)

drop=Part('Drop');drop.rope([(0,0,.78),(0,0,.1),(0,0,-.38),(0,0,-.55)],[.05,.38,.39,.12],'Spit',12)
sys.path.insert(0,str(Path(__file__).resolve().parent))
from crimstalker_pose import crouch,brace_delta
body.v=crouch(body.v)
# A scale landmark behind the reaching blade, at the height of the flooded bypass.
bypass=Part('Bypass')
bypass.rope([(0,-105,0),(0,100,0)],[3.3,3.3],'Plate',24)
for y,r,thick in [(-3,4.6,1.5),(0,6.4,2),(4,6.4,2),(7,4.6,1.)]:
    bypass.rope([(0,y,0),(0,y+thick,0)],[r,r],'Ferrule' if y<0 else 'Plate',32)
for i in range(8):
    angle=i*pi/4
    xx,zz=5.3*cos(angle),5.3*sin(angle)
    bypass.rope([(xx,-1,zz),(xx,7.4,zz)],[.60,.60],'Ferrule',6)
# Both ends elbow down into the submerged works, clear of the reaching arm.
for side,run in [(-1,105),(1,100)]:
    pts=[(0,side*run,0),(0,side*(run+5),-.5),(0,side*(run+9),-3),(0,side*(run+11),-7),(0,side*(run+11),-108)]
    bypass.rope(pts,3.28,'Plate',24,5)
    bypass.rope([(0,side*(run+11),-28),(0,side*(run+11),-25)],[4.2,4.2],'Ferrule',24)
bpy.data.objects.remove(bypass.export(),do_unlink=True)
lamp=Part('SluiceLamp')
lamp.orb((0,0,0),(3.2,3.2,10.5),'SluiceLens',24,16)
for z in [-11,-6,1,7,11]:
    points=[(4.1*cos(i*pi/16),4.1*sin(i*pi/16),z) for i in range(33)]
    lamp.rope(points,.55,'Plate',7,1)
for a in [0,pi*.5,pi,pi*1.5]:lamp.rope([(4.1*cos(a),4.1*sin(a),-11),(4.1*cos(a),4.1*sin(a),11)],.40,'Ferrule')
lamp.rope([(0,0,11),(0,0,16),(0,0,26),(0,4,32),(0,4,175)],[3.6,3.6,1.1,1.1,1.1],'Plate')
bpy.data.objects.remove(lamp.export(),do_unlink=True)
mist=Part('Mist');mist.geo([(-158,0,-34),(158,0,-34),(158,0,34),(-158,0,34)],[(0,1,2,3)],'Veil');bpy.data.objects.remove(mist.export(),do_unlink=True)
o=body.export()
base=o.shape_key_add(name='Basis');press=o.shape_key_add(name='Hand takes weight')
posed=np.array(body.v)+brace_delta(body.v)
press.data.foreach_set('co',(posed*np.array([.01,-.01,.01])).astype('f').ravel())
for frame,value in [(0,0),(365,0),(393,.56),(414,1),(900,1)]:
    press.value=value;press.keyframe_insert(data_path='value',frame=frame)
h=head.export();j=jaw.export();saliva.export();drop.export()
for ob in (h,j,bpy.data.objects['SM_Stalker_Spittle']):ob.location=(-.09,-.49,1.13)
sys.path.insert(0,str(Path(__file__).resolve().parent))
from crimstalker_fangs import build
build()
build_wet_edge(j)
from crimstalker_surface import apply
apply()
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(src/'Crimstalker.blend'),compress=True)

