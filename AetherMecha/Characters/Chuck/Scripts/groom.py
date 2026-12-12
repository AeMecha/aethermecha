"""Cut a short swept crop on Chuck's rest scalp and bind clipped beard fibers to the face."""
import math
import random

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from growth import temple_height, beard_growth

HEAD = 'J_Bip_C_Head'
CENTER = Vector((-.0005, -.006, 1.636))
UP = Vector((0, 0, 1))


def skin_triangles(ob, material):
    data = ob.data
    data.calc_loop_triangles()
    points = [ob.matrix_world @ v.co for v in data.vertices]
    cells = [list(t.vertices) for t in data.loop_triangles
             if data.materials[t.material_index] == material]
    return points, cells


def strand(buffers, root, middle, tip, across, normal, width, u, relief):
    verts, polys, coords = buffers
    first = len(verts)
    verts.extend([root-across*width*.47, root+across*width*.47,
                  middle-across*width, middle+normal*relief, middle+across*width, tip])
    # The shallow central ridge breaks the specular highlight along each clipped tuft.
    tris = [(0, 1, 3), (0, 3, 2), (1, 4, 3), (2, 3, 5), (3, 4, 5)]
    uv = [(u-.003,.07),(u+.003,.07),(u-.007,.52),(u,.52),(u+.007,.52),(u,.93)]
    for tri in tris:
        polys.append(tuple(first+j for j in reversed(tri)))
        coords.append([uv[j] for j in reversed(tri)])


def make_crop(a, surfaces):
    verts, cells = [], []
    for points, triangles in surfaces:
        start = len(verts)
        verts.extend(points)
        for ids in triangles:
            mid = sum((points[i] for i in ids), Vector())/3
            if mid.z < 1.54 or (abs(mid.x)>.089 and mid.z<1.634 and mid.y>-.025):
                continue
            cells.append([start+i for i in ids])
    tree = BVHTree.FromPolygons(verts, cells, all_triangles=True)

    def surface(theta, phi):
        radial = Vector((math.sin(theta)*math.sin(phi), -math.cos(theta)*math.sin(phi), math.cos(phi)))
        hit, n, _, _ = tree.ray_cast(CENTER+.26*radial, -radial, .224)
        if hit is None:
            radius = 1/math.sqrt((radial.x/.091)**2+(radial.y/.104)**2+(radial.z/.113)**2)
            hit = CENTER+radius*radial
        # Smooth shell normals across the baked head's source triangles.
        n = Vector(((hit.x-CENTER.x)/.091**2,(hit.y-CENTER.y)/.104**2,(hit.z-CENTER.z)/.113**2)).normalized()
        return hit,n

    def bottom(theta):
        z = float(temple_height(theta)) + .0025 + .0006*math.sin(77*theta)
        low,high=.1,2.44
        for _ in range(15):
            phi=(low+high)*.5
            if surface(theta,phi)[0].z>z:low=phi
            else:high=phi
        return .5*(low+high)

    segments=144;rows=24
    limits=[bottom(-math.pi+2*math.pi*i/segments) for i in range(segments)]
    def clipped_surface(theta,t):
        at=((theta+math.pi)/(2*math.pi)*segments)%segments
        i=int(at);f=at-i
        angle=limits[i]+f*(limits[(i+1)%segments]-limits[i])
        pos,n=surface(theta,angle*t)
        soft=min(1.,max(0.,(1-t)*12))
        top=max(0.,n.z)
        volume=-.0012+soft*(.0041+.0050*top**2)
        return pos+n*volume,n

    cap,faces,uvs=[],[],[]
    for j in range(rows):
        t=(j+.11)/(rows-1+.11)
        for i in range(segments):
            theta=2*math.pi*i/segments-math.pi
            cap.append(clipped_surface(theta,t)[0])
    def uv(u,v):
        return (.015+.455*(u+.065*math.sin(2*math.pi*u)*(1-v)),v)
    for j in range(rows-1):
        for i in range(segments):
            n=(i+1)%segments
            faces.append((j*segments+i,(j+1)*segments+i,(j+1)*segments+n,j*segments+n))
            uvs.append([uv(u,v) for u,v in [(i/segments,j/(rows-1)),(i/segments,(j+1)/(rows-1)),((i+1)/segments,(j+1)/(rows-1)),((i+1)/segments,j/(rows-1))]])
    pole=len(cap);cap.append(clipped_surface(0.,0.)[0])
    for i in range(segments):
        faces.append((pole,i,(i+1)%segments))
        uvs.append([(.24,0),uv(i/segments,.005),uv((i+1)/segments,.005)])
    a.mesh('Norwood III | fitted silver crop',cap,faces,uvs,'CropFiber',HEAD)
    buffers=([],[],[]);rng=random.Random(51906)
    for i in range(9600):
        edge=i>=6500
        theta=rng.uniform(-1.48,1.48) if edge and i%4 else rng.uniform(-math.pi,math.pi)
        # Distribute by projected surface area, including the receding edge.
        t=rng.uniform(.950,1.017) if edge else math.sqrt(rng.uniform(.0001,1.))
        p,n=clipped_surface(theta,t)
        if edge:
            at=((theta+math.pi)/(2*math.pi)*segments)%segments
            j=int(at);limit=limits[j]+(at-j)*(limits[(j+1)%segments]-limits[j])
            # Short, individually staggered roots meet the skin across the fade.
            skin,_=surface(theta,limit*t)
            p=max((p,skin+n*.00042),key=lambda v:(v-CENTER).length_squared)
        upper=max(0.,n.z)
        front=max(0.,-n.y)
        sweep=Vector((.47+.19*upper,1.,-.69+1.11*front+.12*math.sin(21*p.x)))
        tangent=(sweep-n*sweep.dot(n)).normalized()
        side=n.cross(tangent).normalized()
        tangent=(tangent+side*rng.uniform(-.16,.16)).normalized()
        length=(.0058+.0105*upper)*rng.uniform(.70,1.24)
        width=(.00029+.00051*upper)*rng.uniform(.55,1.35)
        lift=(.00031+.00090*upper)*rng.uniform(.55,1.35)
        # The tip follows the skull arc instead of leaving long, pointed flyaways.
        root=p-n*.00055
        mid=p+tangent*(length*.49)+n*lift
        tip=p+tangent*length+n*(.0004-length*length/.20)+side*rng.uniform(-.0009,.0009)
        if edge:
            width*=.62
            length*=rng.uniform(.61,1.05)
            mid=p+tangent*length*.49+n*.0009
            tip=p+tangent*length+n*(.0004-length*length/.20)+side*rng.uniform(-.00045,.00045)
        tone=.50+.48*rng.betavariate(2.,2.4)
        strand(buffers,root,mid,tip,side,n,width,tone,width*.32)
    a.mesh('Clipped gray locks | crown and temples',*buffers,'CropFiber',HEAD)


def make_beard(a, face, points, triangles):
    rng=np.random.default_rng(418)
    cells=np.asarray(triangles,dtype=int)
    positions=np.asarray(points,dtype=float)
    tri=positions[cells]
    areas=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)*.5
    selected=rng.choice(len(cells),size=round(areas.sum()*320000),p=areas/areas.sum())
    bary=rng.random((len(selected),2))
    flip=bary.sum(axis=1)>1;bary[flip]=1-bary[flip]
    bary=np.column_stack((1-bary.sum(axis=1),bary))
    p=(tri[selected]*bary[:,:,None]).sum(axis=1)
    keep=rng.random(len(p))<beard_growth(*p.T)
    selected,bary,p=selected[keep],bary[keep],p[keep]
    transform=face.matrix_world
    normal_matrix=transform.to_3x3().inverted().transposed()
    normals=np.array([(normal_matrix@v.normal).normalized()[:] for v in face.data.vertices])
    buffers=([],[],[])
    for index,pos,weights in zip(selected,p,bary):
        n=Vector((normals[cells[index]]*weights[:,None]).sum(axis=0)).normalized()
        root=Vector(pos)
        x,y,z=root
        moustache=abs(x)<.033 and z>1.544
        down=Vector((math.copysign(.92 if moustache else .16,x),.14,-.53 if moustache else -1.))
        tangent=down-n*n.dot(down)
        if tangent.length<.09:tangent=Vector((.04,-1.,-.15))
        tangent.normalize();side=n.cross(tangent).normalized()
        tangent=(tangent+side*rng.uniform(-.24,.24)).normalized()
        length=(.0031 if moustache else .0055+.0014*max(0.,1.-abs(x)/.05))*rng.uniform(.69,1.17)
        width=rng.uniform(.00013,.00029)
        mid=root+tangent*length*.48+n*length*.17
        tip=root+tangent*length+n*length*.24
        tone=.50+.48*(rng.uniform(.55,1.) if rng.random()<.29 else rng.beta(1.3,4.))
        strand(buffers,root-n*.00045,mid,tip,side,n,width,tone,width*.28)
    assert len(p)>900,len(p)
    beard=a.mesh('Short pepper beard | expression bound',*buffers,'BeardFiber',HEAD)

    # Each fiber follows its three attachment vertices on every original face shape.
    # Join to the expressive face so the VRM and Unreal need one set of mouth controls.
    base=np.empty(len(beard.data.vertices)*3,np.float32)
    beard.data.vertices.foreach_get('co',base)
    base=base.reshape(-1,3)
    beard.shape_key_add(name='Basis')
    original=face.data.shape_keys.key_blocks
    source=np.empty(len(face.data.vertices)*3,np.float32)
    original[0].data.foreach_get('co',source)
    source=source.reshape(-1,3)
    for k in list(original)[1:]:
        coords=np.empty_like(source)
        k.data.foreach_get('co',coords.ravel())
        delta=(coords-source)@np.array(transform.to_3x3()).T
        shifts=(delta[cells[selected]]*bary[:,:,None]).sum(axis=1)
        dest=beard.shape_key_add(name=k.name,from_mix=False)
        dest.data.foreach_set('co',np.ascontiguousarray(base+np.repeat(shifts,6,axis=0),dtype=np.float32).ravel())
    bpy.ops.object.select_all(action='DESELECT');face.select_set(True);beard.select_set(True)
    bpy.context.view_layer.objects.active=face;bpy.ops.object.join()
    print('Cropped beard fibers:',len(p))


def cut(a,face,body):
    a.material('CropFiber','CropFiber',.64)
    a.material('BeardFiber','BeardFiber',.78)
    for name,spec in [('CropFiber',.24),('BeardFiber',.19)]:
        a.MATERIALS[name].node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=spec
        a.DESCRIPTORS[name]['spec']=spec
    facial=skin_triangles(face,a.MATERIALS['Face'])
    scalp=skin_triangles(body,a.MATERIALS['Skin'])
    make_crop(a,[facial,scalp])
    make_beard(a,face,*facial)
