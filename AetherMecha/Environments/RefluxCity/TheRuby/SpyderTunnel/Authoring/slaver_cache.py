"""Macro fluid insert. Centimetres relative to the lower jaw, Z up."""
from pathlib import Path
import bpy, math
import numpy as np

scene=bpy.context.scene
scene.render.fps=24
scene.frame_start=0
scene.frame_end=64
out=Path(__file__).resolve().parents[1]/'Source/GC_Crimstalker_FallingSaliva.abc'
def ease(x):
    x=np.clip(x,0,1)
    return x*x*(3-2*x)
def fluid(f):
    verts=[];faces=[]
    def bands(layers,closed=False):
        v=np.asarray(layers);rows,n,_=v.shape;base=len(verts)
        verts.extend(v.reshape(-1,3))
        for row in range(rows if closed else rows-1):
            for j in range(n):
                a=base+row*n; b=base+((row+1)%rows)*n
                faces.append((a+j,a+(j+1)%n,b+(j+1)%n,b+j))
    ang=np.arange(20)*2*np.pi/20
    def bead(center,radii,stretch=0.):
        layers=[]
        for lat in np.linspace(-np.pi/2+.006,np.pi/2-.006,16):
            taper=1.-stretch*np.sin(lat)
            layers.append(center+np.c_[radii[0]*taper*np.cos(lat)*np.cos(ang),radii[1]*taper*np.cos(lat)*np.sin(ang),np.full(20,radii[2]*np.sin(lat))])
        bands(layers)
    floor=-86.
    # At release the wet neck pinches shut and recoils against the lower teeth.
    for j,(x,y,length,detach,size) in enumerate([(0,0,15.,30,1.13),(2.9,-.32,8.2,35,.58),(-2.5,-.62,5.8,47,.46)]):
        draw=ease((f+3-j*2)/(detach+3-j*2))
        recoil=ease((f-detach)/6)
        neck=1.2+draw*length
        left=neck*(1.-.90*recoil)
        layers=[]
        for u in np.linspace(0,1,32):
            radius=size*(.024+.71*(1-u)**3+.16*(1.-.78*draw)+.16*np.exp(-((u-.87)/.14)**2))*(1.-.80*recoil*u)
            center=np.array([x+.49*np.sin(u*3+.04*f)*u,y+.46*u,-left*u+.2*j])
            layers.append(center+np.c_[radius*np.cos(ang),radius*.87*np.sin(ang),0*ang])
        bands(layers[::-1])
        fall=max(0,f-detach)
        z=-neck-.852*fall*fall+.2*j
        gain=(.30+.7*draw)*(1-ease((floor+1.35-z)/2.7))
        center=np.array([x+.49*np.sin(3+.04*min(detach,f))+.024*fall,y+.46+.012*fall,max(floor+.16,z)])
        bead(center,np.maximum(.001,[size*gain,size*.87*gain,size*(1.32+.48*draw+.04*min(fall,7))*gain]),.25)
    # Splash skirt and a shallow film flatten onto the damp concrete lip.
    age=f-39
    u=np.clip(age/9,0,1);amp=np.sin(np.pi*u)**.82
    theta=np.linspace(0,2*np.pi,80,endpoint=False);radius=.012+3.8*ease(age/9)
    layers=[]
    for v in np.linspace(0,1,12):
        rise=amp*v**1.4*(1.48+.61*np.sin(7*theta+.4)+.42*np.sin(11*theta))
        r=radius*(.36+.64*v)*(1+.045*np.sin(6*theta+.3)+.03*np.sin(3*theta))
        layers.append(np.c_[.62+r*np.cos(theta),.55+.86*r*np.sin(theta),floor+.035+rise-.095*ease((age-8)/5)])
    bands(layers)
    for j in range(7):
        ang0=j*2.399+.43;flight=np.clip((age-.4-(j%3)*.2)/(7+j%4),0,1)
        reach=flight*(3.8+j*.37)
        center=np.array([.62+reach*np.cos(ang0),.55+reach*np.sin(ang0),floor+.06+4*flight*(1-flight)*(1.65+.3*(j%4))])
        rad=.24*np.sin(np.pi*flight)+.003
        bead(center,(rad,rad*.82,rad*1.45),.12)
    for j,delay in enumerate((0.,3.8,9.)):
        wave=np.clip((age-delay)/23,0,1);r=.016+(11.6-1.0*j)*wave**.78
        height=(.14-.024*j)*math.sin(math.pi*wave)**.65
        layers=[]
        for v in np.linspace(0,2*np.pi,10,endpoint=False):
            rr=(r+(.004+height)*np.cos(v))*(1+.037*np.sin(5*theta+wave)+.065*np.cos(2*theta))
            layers.append(np.c_[.62+rr*np.cos(theta),.55+.85*rr*np.sin(theta),floor-.047+height*(.41+np.sin(v)+.31*np.cos(3*theta+j)+.19*np.sin(7*theta))])
        bands(layers,True)
    return np.ascontiguousarray(np.array(verts)[:,[0,2,1]]*[1,-1,1],dtype='f4'),faces
verts,faces=fluid(0);mesh=bpy.data.meshes.new('Jaw filament, falling beads and puddle contact')
mesh.from_pydata(verts.tolist(),[],faces);mesh.update();ob=bpy.data.objects.new('Slaver',mesh)
bpy.context.collection.objects.link(ob);mesh.materials.append(bpy.data.materials.new('Saliva'))
mesh.polygons.foreach_set('use_smooth',[True]*len(mesh.polygons));ob.shape_key_add(name='Rest')
shape=mesh.shape_keys;shape.use_relative=False
for f in range(1,65):
    key=ob.shape_key_add(name='Fluid_%02d'%f);key.data.foreach_set('co',fluid(f)[0].ravel())
for f,block in enumerate(shape.key_blocks):
    block.interpolation='KEY_LINEAR';shape.eval_time=block.frame;shape.keyframe_insert(data_path='eval_time',frame=f)
for layer in shape.animation_data.action.layers:
    for strip in layer.strips:
        for bag in strip.channelbags:
            for fc in bag.fcurves:
                for key in fc.keyframe_points:key.interpolation='LINEAR'
scene.frame_set(0);bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
bpy.ops.wm.alembic_export(filepath=str(out),start=0,end=64,selected=True,flatten=True,uvs=False,normals=True,face_sets=True,global_scale=1.)
print('FLUID',len(verts),len(faces),out)
