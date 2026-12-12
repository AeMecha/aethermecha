"""Tapered barbered crop. Sample the head surface so the silhouette remains close to the scalp."""
import math, random
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import groom
C=groom.CENTER
def cut(a,surfaces):
    verts=[];faces=[]
    for points,tris in surfaces:
        offset=len(verts);verts.extend(points)
        for ids in tris:
            mid=sum((points[i] for i in ids),Vector())/3
            if mid.z>=1.54 and not (abs(mid.x)>.089 and mid.z<1.634 and mid.y>-.025):
                faces.append([offset+i for i in ids])
    tree=BVHTree.FromPolygons(verts,faces,all_triangles=True)
    def skin(theta,phi):
        ray=Vector((math.sin(theta)*math.sin(phi),-math.cos(theta)*math.sin(phi),math.cos(phi)))
        p=tree.ray_cast(C+.26*ray,-ray,.224)[0]
        if p is None:p=C+ray/math.sqrt((ray.x/.091)**2+(ray.y/.104)**2+(ray.z/.113)**2)
        n=Vector(((p.x-C.x)/.091**2,(p.y-C.y)/.104**2,(p.z-C.z)/.113**2)).normalized()
        return p,n
    seg=160;rings=33;limits=[]
    for j in range(seg):
        t=math.tau*j/seg-math.pi;z=groom.temple_height(t)+.0036+.0007*math.sin(61*t)
        low,hi=.1,2.44
        for _ in range(13):
            ph=(low+hi)/2
            if skin(t,ph)[0].z>z:low=ph
            else:hi=ph
        limits.append(.5*(low+hi))
    def surface(theta,v):
        k=(theta/math.tau+.5)*seg;j=math.floor(k);k-=j
        angle=(1-k)*limits[j%seg]+k*limits[(j+1)%seg];p,n=skin(theta,v*angle)
        fade=min(1.,max(0.,(1-v)*10));return p+n*(-.00025+fade*(.00089+.0023*max(n.z,0)**2)),n
    cap=[];tri=[];uv=[]
    for i in range(rings):
        v=(i+.05)/(rings-1+.05)
        for j in range(seg):cap.append(surface(j/seg*math.tau-math.pi,v)[0])
    for i in range(rings-1):
        for j in range(seg):
            n=(j+1)%seg;tri.append((i*seg+j,(i+1)*seg+j,(i+1)*seg+n,i*seg+n))
            uv.append([(j/seg,i/(rings-1)),(j/seg,(i+1)/(rings-1)),((j+1)/seg,(i+1)/(rings-1)),((j+1)/seg,i/(rings-1))])
    pole=len(cap);cap.append(surface(0,0)[0])
    for j in range(seg):
        tri.append((pole,j,(j+1)%seg));uv.append([(.5,0),(j/seg,.001),((j+1)/seg,.001)])
    a.mesh('Close fade | scalp and clipped roots',cap,tri,uv,'Fade',groom.HEAD)
    buf=([],[],[]);rng=random.Random(51906)
    for j in range(5550):
        theta=rng.uniform(-math.pi,math.pi)
        v=(rng.uniform(.91,1.015) if j<850 else math.sqrt(rng.random()))
        p,n=surface(theta,v);top=max(n.z,0.);sweep=Vector((.26+.19*top,.93,-.70+.83*max(-n.y,0.)))
        tangent=(sweep-n*sweep.dot(n)).normalized();cross=n.cross(tangent).normalized()
        tangent=(tangent+cross*rng.uniform(-.23,.23)).normalized()
        length=(.0024+.0031*top)*rng.uniform(.64,1.14);width=(.00018+.00018*top)*rng.uniform(.60,1.18)
        mid=p+tangent*length*.47+n*.00052;tip=p+tangent*length+n*(.00048-length*length/.19)
        groom.strand(buf,p-n*.00017,mid,tip,cross,n,width,.5+.48*rng.betavariate(2,2.3),width*.35)
    a.mesh('Short brown clipper strokes',*buf,'CropFiber',groom.HEAD)
