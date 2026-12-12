"""Animate four liquid-metal blades from fixed gum sockets, with saliva carried on the crests."""
import bpy, math, json
import numpy as np
from pathlib import Path
src=Path(__file__).resolve().parents[1]/'Source'
def ease(v):
    v=np.clip(v,0,1);return v*v*(3-2*v)
def form(i,frame):
    side=(-1,1)[i//2];outer=i%2;x0=side*(10.7+2.65*outer);y0=12.8-4.4*outer
    frac=np.linspace(0,1,39)[:,None];f=frame-(i%2)*8-(i//2)*4;t=f/24
    # The front near blade is the listener. Its neighbours only brace the jaw.
    # The long still interval straddles a voiced phrase; the subsequent advances
    # use the two measured gaps in Spyder's delivery at 3.44 and 4.42 seconds.
    if i==0:
        reach=(.24*ease((frame-482)/42)+.12*ease((frame-632)/29)
               +.20*ease((frame-682)/10)+.41*ease((frame-706)/22)+.11*ease((frame-730)/24))
    else:
        reach=(.13,.21,.095)[i-1]*ease((f-486)/54)+(.055,.12,.065)[i-1]*ease((f-712)/65)
    aimed=ease((frame-674)/13) if i==0 else 0.
    follow=ease((frame-841)/54) if i==0 else 0.
    size=1-.26*outer;wave=(.8*np.sin(frac*4+i)+.22*np.sin(t*.57+frac*4+i))*(i!=0)
    dx=side*(5.7*np.sin(frac*np.pi*.86)+reach*(6.4*frac**1.50+4*frac**2*wave))
    dx+=frac**2*(13.5*aimed+14*follow)
    dy=size*(20.7*np.sin(frac*np.pi*.52)**1.31+reach*68.0*frac**1.52)
    dz=size*(-24.1*frac-.9*np.sin(frac*np.pi)+reach*(18.1*frac**2+5.3*frac**2*wave))+frac**2*(8*aimed+6*follow)
    p=np.c_[x0+dx,y0+dy,-2.4+dz]
    radius=(.045+1.98*(1-frac)**.74+.21*np.sin(frac*5))*(1-.15*reach*frac)
    return p,radius,reach
def tube(p,r,n):
    tangent=np.gradient(p,axis=0);tangent/=np.linalg.norm(tangent,axis=1)[:,None]
    normal=np.cross(tangent,[1.,0.,0.]);normal/=np.linalg.norm(normal,axis=1)[:,None]
    bitan=np.cross(tangent,normal);theta=2*np.pi*np.arange(n)/n
    return (p[:,None,:]+r[:,None,:]*(np.cos(theta)[None,:,None]*normal[:,None,:]+np.sin(theta)[None,:,None]*bitan[:,None,:])).reshape(-1,3)
def makeup(f,drool):
    bundles=[];ends=[]
    for k in range(4):
        p,r,q=form(k,f)
        if drool:
            frac=np.linspace(0,1,12)[:,None]
            if k<2:
                a=form(0,f)[0][27];b=form(1,f)[0][27]
                # Two halves share an exact midpoint up to the break. Their ends
                # then recoil to the blades while the tiny detached bead falls.
                recoil=ease((f-709)/8)
                v=frac*(.5-.473*recoil)
                if k==1:v=1-v
                line=a+(b-a)*v
                line[:,2]-=(4.1+1.5*q)*np.sin(np.pi*v[:,0])*(1-.7*recoil)
                r=(.29*(1-frac)**2+.18/(1+np.linalg.norm(a-b)/12))*(1.-recoil*.52)
            else:
                root=p[31];height=(4 if k==2 else 2.8)+1.2*math.sin(f*.030+k)**2
                line=root+np.c_[frac*.26*np.sin(f*.045+k),frac*(-.22+.7*q),-height*frac]
                r=.23*(1-frac)**2+.11+.14*np.exp(-((frac-.90)/.10)**2);r[-1]=.035
            p=line;ends.append(line[-1].tolist())
        bundles.append(tube(p,r,10 if drool else 16))
    if drool:
        # Two fine wet adhesions on the near side are visible against the dark gum.
        # Both ends stay rooted before the click. The fine end snaps back to its anchor.
        blade=form(0,f)[0];u=np.linspace(0.,1.,12)[:,None]
        for j in range(2):
            anchor=np.array([-13.05-.43*j,12.33+j*1.18,-1.73+.44*j])
            tip=blade[5+j*2].copy()+np.array([-1.67,.04,.38])
            recoil=ease((f-709-j)/(5.0+.9*j));stretch=ease((f-682)/22.)
            tip=(1.-.975*recoil)*(tip-anchor)+anchor
            line=anchor+(tip-anchor)*u;line[:,2]-=np.sin(np.pi*u[:,0])*(.39+.70*stretch)*(1.-recoil)
            radius=(.12+.042*np.cos(u*np.pi*2.))*(1.-.31*stretch)*(1.-.57*recoil)
            bundles.append(tube(line,radius,10))
    return np.concatenate(bundles),ends
def faces(rows,sides,count=4):
    polys=[]
    for j in range(count):
        off=j*rows*sides
        for i in range(rows-1):
            for k in range(sides):
                a=off+i*sides+k;b=off+i*sides+(k+1)%sides;polys.append((a,b,b+sides,a+sides))
        tip=off+(rows-1)*sides
        for k in range(1,sides-1):
            polys.append((off,off+k+1,off+k));polys.append((tip,tip+k,tip+k+1))
    return polys
def linear(shape):
    for l in shape.animation_data.action.layers:
        for st in l.strips:
            for bag in st.channelbags:
                for curve in bag.fcurves:
                    for key in curve.keyframe_points:key.interpolation='LINEAR'
def gingiva(f):
    # Three sectors cling to the shaft at different depths. On the wet click
    # the adhesion fails and the scalloped edge recoils toward its rooted end.
    path,radius,reach=form(0,f);pieces=[];faces=[]
    for j,(angle,span,stick) in enumerate([(0.25,2.15,.20),(2.68,1.14,.135),(4.06,1.86,.17)]):
        release=ease((f-709-j*.8)/(5.2+j));pull=ease((f-680)/28)
        end=.065+stick*(.33+.67*pull)*(1.-.96*release)
        for row in range(12):
            v=row/11
            for col in range(15):
                u=col/14;th=angle+span*u
                frac=.007+v*(end*(.59+.41*np.sin(np.pi*u))+.015*np.sin(3*th+.7*j))
                at=np.clip(frac*38,0,37.99);k=int(at);blend=at-k
                center=path[k]*(1-blend)+path[k+1]*blend
                tangent=path[k+1]-path[k];tangent/=np.linalg.norm(tangent)
                n=np.cross(tangent,[1.,0.,0.]);n/=np.linalg.norm(n);b=np.cross(tangent,n)
                skin=(radius[k,0]*(1-blend)+radius[k+1,0]*blend)+.09+.49*(1-v)**2+.078*np.sin(8*th-3*v)
                point=center+skin*(np.cos(th)*n+np.sin(th)*b)
                pieces.append(point)
                if row and col:
                    h=len(pieces)-1;faces.append((h-16,h-1,h,h-15))
    return np.asarray(pieces),faces

def build():
    sc=bpy.context.scene;sc.render.fps=24;sc.frame_start=0;sc.frame_end=900
    for part in ('Fangs','Drool','Gingiva'):
        drool=part=='Drool'
        name='Crimstalker_'+part
        frames=sorted(set(range(0,901,4))|set(range(705,720)))
        cache={f:(gingiva(f)[0] if part=='Gingiva' else makeup(f,drool)[0]) for f in frames}
        polygons=gingiva(0)[1] if part=='Gingiva' else faces(12 if drool else 39,10 if drool else 16,6 if drool else 4)
        mat='Gingiva' if part=='Gingiva' else 'Spit' if drool else 'Quicksilver'
        for native in (False,True):
            def coords(f):
                ue=cache[f]
                return np.ascontiguousarray(ue[:,[0,2,1]]*[1,-1,1] if native else ue*[.01,-.01,.01],dtype='f4')
            mesh=bpy.data.meshes.new(name);mesh.from_pydata(coords(0).tolist(),[],polygons);mesh.update()
            ob=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(ob)
            mesh.materials.append(bpy.data.materials.get(mat) or bpy.data.materials.new(mat))
            mesh.polygons.foreach_set('use_smooth',[True]*len(mesh.polygons))
            ob.shape_key_add(name='Rest');shape=mesh.shape_keys;shape.use_relative=False;shape.key_blocks[0].interpolation='KEY_LINEAR'
            for f in frames[1:]:
                block=ob.shape_key_add(name=f'Flow_{f:03d}');block.data.foreach_set('co',coords(f).ravel());block.interpolation='KEY_LINEAR'
            for j,f in enumerate(frames):
                evaltime=shape.key_blocks[j].frame
                shape.eval_time=evaltime;shape.keyframe_insert(data_path='eval_time',frame=f)
            linear(shape);sc.frame_set(0)
            if native:
                bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
                bpy.ops.wm.alembic_export(filepath=str(src/('GC_'+name+'.abc')),start=0,end=900,selected=True,flatten=True,uvs=False,normals=True,face_sets=True,global_scale=1.)
                bpy.data.objects.remove(ob,do_unlink=True);bpy.data.meshes.remove(mesh)
            else:ob.location=(-.09,-.49,1.13)
    taps=[makeup(f,True)[1] for f in range(901)]
    (src/'CrimstalkerFangTips.json').write_text(json.dumps(np.round(taps,4).tolist(),separators=(',',':')))
    sc.frame_set(0)

