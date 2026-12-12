"""Chisel-shaped mandibular arch and its continuous sheet of flowing amalgam.

Model coordinates are centimetres, +Y towards the mouth, +Z up.
"""
import math
from pathlib import Path
PERIOD=96
def edge(x):
    if isinstance(x,(int,float)):
        a=math.sqrt(x*x+.21)
        return 17.75-.32*a-.037*a*a+.12*math.sin(.56*x), -19.6+.105*a+.019*a*a+.11*math.sin(.79*x)
    import numpy as np
    a=np.sqrt(np.asarray(x)**2+.21)
    return 17.75-.32*a-.037*a*a+.12*np.sin(.56*x), -19.6+.105*a+.019*a*a+.11*np.sin(.79*x)

def blade(part):
    import numpy as np
    x=np.linspace(-12.65,12.65,127);y,z=edge(x)
    a=np.abs(x);thickness=3.5-.013*a*a
    # A broad dental seat collapses to a narrow, bevelled cutting edge.
    profile=[(.02,.00),(.17,.09),(.54,.57),(.42,.87),(-.08,1.),(-1.68,1.02),
             (-3.30,.87),(-3.40,.62),(-2.30,.38),(-.44,.06)]
    vertices=[]
    for i in range(len(x)):
        vertices.extend((x[i],y[i]+dy,z[i]+v*thickness[i]) for dy,v in profile)
    n=len(profile);faces=[]
    for i in range(len(x)-1):
        for j in range(n):
            a=i*n+j;b=i*n+(j+1)%n
            faces.append((a,b,b+n,a+n))
    faces.extend([tuple(reversed(range(n))),tuple(range(len(vertices)-n,len(vertices)))])
    part.geo(vertices,faces,'Ash')

def ease(s):
    import numpy as np
    s=np.clip(s,0.,1.);return s*s*(3.-2.*s)

def sheet(f):
    import numpy as np
    # Every ring belongs to the same film. The connected underside feeds
    # rivulets as waves converge, then recoils when their tips break away.
    x=np.linspace(-12.55,12.55,181);y,z=edge(x)
    theta=2*np.pi*f/PERIOD;omega=theta*2
    a=np.linspace(0,2*np.pi,24,endpoint=False)
    cross=np.cos(a)[None,:];side=np.sin(a)[None,:]
    bottom=(1.-cross)*.5
    wave=np.sin(.61*x-omega+.4*np.sin(.21*x+theta))
    backwash=np.cos(.89*x+theta+.32*np.sin(omega))
    reach=1.12+.55*wave+.32*backwash
    thickness=.43+.14*wave+.095*backwash
    sites=[(-11.3,.49,2,2.6),(-9.,.83,2,4.8),(-6.6,.14,3,3.1),(-4.4,.68,2,5.7),
           (-2.05,.37,3,2.85),(.45,.94,2,4.3),(2.65,.26,2,3.9),(5.10,.73,3,4.6),
           (7.3,.07,2,3.2),(9.55,.54,3,4.5),(11.45,.22,2,2.8)]
    drops=[]
    for j,(base,offset,cycles,longest) in enumerate(sites):
        v=(f/PERIOD*cycles+offset)%1.
        centre=base+.72*np.sin(omega+1.30*j)+.27*np.cos(theta+.71*j)
        extended=ease(v/.69)*(1-ease((v-.69)/.22))
        width=.46+.18*np.sin(.56*j)**2+.22*(1.-extended)
        reach+=longest*extended*np.exp(-((x-centre)/width)**2)
        thickness+=.17*np.exp(-((x-centre)/(.9+width))**2)*extended
        # The detached drop starts at the tip's release position rather than
        # following the lateral surface wave during its fall.
        age=max(0.,(v-.69)*PERIOD/cycles)
        release=theta-age*2*np.pi/PERIOD
        u=base+.72*np.sin(2*release+1.30*j)+.27*np.cos(release+.71*j)
        ey,ez=edge(u)
        release_wave=np.sin(.61*u-2*release+.4*np.sin(.21*u+release))
        release_back=np.cos(.89*u+release+.32*np.sin(2*release))
        tip=ez-(1.12+.55*release_wave+.32*release_back+longest)
        radius=.28+.16*np.sin(j*.84)**2
        rad=radius*(1-ease((age-8.8)/2.1))+.003
        if v<.69:
            ey,ez=edge(centre);u=centre
            surface=1.12+.55*np.sin(.61*u-omega+.4*np.sin(.21*u+theta))+.32*np.cos(.89*u+theta+.32*np.sin(omega))
            tip=ez-surface-longest*extended
            rad=radius*ease(v/.62)+.003
        height=tip-.045*age-.81*age*age
        drops.append((u+.018*age*np.cos(j),ey+.35,height,rad))
    root=.83+.18*wave
    zz=z[:,None]+root[:,None]*(1.-bottom)-reach[:,None]*bottom
    yy=y[:,None]+.18+.27*bottom+(thickness[:,None]*(1+.24*bottom))*side+.12*wave[:,None]*bottom
    xx=x[:,None]+bottom*(.17*wave+.10*backwash)[:,None]
    surfaces=[np.stack([xx,yy,zz],axis=-1)]
    for x0,y0,z0,r in drops:
        b=np.linspace(-np.pi/2+.004,np.pi/2-.004,13)[:,None]
        rr=r*np.cos(b)*(1.-.2*np.sin(b))
        surfaces.append(np.stack([x0+rr*cross,y0+.89*rr*side,np.broadcast_to(z0+1.49*r*np.sin(b),(13,24))],axis=-1))
    return surfaces

def build(jaw):
    import bpy,numpy as np
    from crimstalker_fangs import linear
    sc=bpy.context.scene;sc.render.fps=24
    meshes=sheet(0);faces=[];base=0
    for n,mesh in enumerate(meshes):
        rows,cols=mesh.shape[:2]
        for i in range(rows-1):
            for j in range(cols):
                a=base+i*cols+j;b=base+i*cols+(j+1)%cols
                face=(a,b,b+cols,a+cols)
                faces.append(tuple(reversed(face)) if n==0 else face)
        tip=base+(rows-1)*cols
        for k in range(1,cols-1):
            ends=[(base,base+k+1,base+k),(tip,tip+k,tip+k+1)]
            faces.extend(tuple(reversed(face)) if n==0 else face for face in ends)
        base+=rows*cols
    src=Path(__file__).resolve().parents[1]/'Source'
    cache=[np.concatenate([m.reshape(-1,3) for m in sheet(f)]) for f in range(PERIOD+1)]
    assert np.allclose(cache[0],cache[-1],atol=.0001)
    for native in (False,True):
        def coords(f):
            p=cache[f];return np.ascontiguousarray(p[:,[0,2,1]]*[1,-1,1] if native else p*[.01,-.01,.01],dtype='f4')
        mesh=bpy.data.meshes.new('Crimstalker | liquid edge');mesh.from_pydata(coords(0).tolist(),[],faces);mesh.update()
        ob=bpy.data.objects.new('Crimstalker_JawFilm',mesh);bpy.context.collection.objects.link(ob)
        mat=bpy.data.materials.get('JawAlloy') or bpy.data.materials.new('JawAlloy');mesh.materials.append(mat)
        mat.diffuse_color=(.29,.25,.25,1);mat.use_nodes=True;p=mat.node_tree.nodes.get('Principled BSDF')
        p.inputs['Base Color'].default_value=mat.diffuse_color;p.inputs['Metallic'].default_value=.94;p.inputs['Roughness'].default_value=.14
        mesh.polygons.foreach_set('use_smooth',[True]*len(faces))
        ob.shape_key_add(name='Cast');shape=mesh.shape_keys;shape.use_relative=False
        for f in range(1,PERIOD+1):
            block=ob.shape_key_add(name='Flow_%02d'%f);block.data.foreach_set('co',coords(f).ravel())
        for f,block in enumerate(shape.key_blocks):
            block.interpolation='KEY_LINEAR';shape.eval_time=block.frame;shape.keyframe_insert(data_path='eval_time',frame=f)
        linear(shape)
        if native:
            sc.frame_set(0);bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
            bpy.ops.wm.alembic_export(filepath=str(src/'GC_Crimstalker_JawFilm.abc'),start=0,end=PERIOD,selected=True,flatten=True,uvs=False,normals=True,face_sets=True,global_scale=1.)
            bpy.data.objects.remove(ob,do_unlink=True);bpy.data.meshes.remove(mesh)
        else:
            ob.parent=jaw
            for layer in shape.animation_data.action.layers:
                for strip in layer.strips:
                    for bag in strip.channelbags:
                        for curve in bag.fcurves:curve.modifiers.new('CYCLES')
    sc.frame_set(0)
