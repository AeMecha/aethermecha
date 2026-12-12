"""Conform a flat diffuser to the hatch reveal and fit demister louvers beside the header."""
import bisect
functions(here.parent/'EX47E_Industrial/model.py',{'rail','smooth_path','sweep'})
functions(here.parents[2]/'DreamsTunnel/Authoring/tunnel.py',{'box'})
def hoop(side):
    return [(x*side,y,z) for x,y,z in [(.335,-.11,.19),(.470,-.164,.36),(.515,-.134,.78),(.517,-.133,1.19),(.459,-.112,1.39),(.326,-.064,1.53),(.07,-.048,1.563)]]
def header(side):return [(side*.071,-.114,1.544),(side*.264,-.115,1.547),(side*.373,-.084,1.515)]
g=Batch()
for side in (-1,1):
    rail(hoop(side),.019,'Amber');rail(header(side),.012,'Amber')
    for j in range(3):box((side*.519,-.137,.495+j*.23),(.059,.042,.023),'Graphite')
kd=KDTree(len(g.v))
for i,p in enumerate(g.v):kd.insert(p,i)
kd.balance();bm=bmesh.new();bm.from_mesh(cab.data)
vs={v for v in bm.verts if kd.find(v.co)[2]<.000018}
fs=[f for f in bm.faces if all(v in vs for v in f.verts)]
assert len(fs)==len(g.faces),(len(fs),len(g.faces))
bmesh.ops.delete(bm,geom=fs,context='FACES');bm.to_mesh(cab.data);bm.free()
lining=[p.vertices[:] for p in cab.data.polygons if cab.data.materials[p.material_index].name=='CabAbsorber']
wall=BVHTree.FromPolygons([v.co for v in cab.data.vertices],lining)
def bl(p):return V((p.x,-p.y,p.z))
g=Batch()
def wrap(outline,next_ring):
    for k in range(len(outline)):g.face([outline[k-1],next_ring[k-1],next_ring[k],outline[k]],'CabSatin')
for side in (-1,1):
    curve=[];normals=[]
    for p in smooth_path(hoop(side),12):
        origin=V((0,p.y,.83))
        hit,n,_,_=wall.ray_cast(bl(origin),bl(p-origin).normalized(),1.65)
        assert hit is not None,(side,p)
        hit=bl(hit);n=bl(n)
        if n.dot(origin-hit)<0:n=-n
        curve.append(hit);normals.append(n)
    cum=[0.]
    for a,b in zip(curve,curve[1:]):cum.append(cum[-1]+(a-b).length)
    length=cum[-1]
    def frame(dist):
        i=max(0,min(len(curve)-2,bisect.bisect_right(cum,dist)-1))
        t=(dist-cum[i])/(cum[i+1]-cum[i]);p=curve[i].lerp(curve[i+1],t)
        tangent=(curve[min(i+2,len(curve)-1)]-curve[max(0,i-1)]).normalized()
        inward=normals[i].lerp(normals[i+1],t).normalized()
        facing=(inward+V((0,-.78,0)));facing=(facing-tangent*facing.dot(tangent)).normalized()
        across=facing.cross(tangent).normalized()
        return p,tangent,across,facing
    def extrusion(lo,hi,profile,materials,cap):
        n=max(1,math.ceil((hi-lo)/.013));rows=[]
        for j in range(n+1):
            p,axis,u,norm=frame(lo+(hi-lo)*j/n);rows.append([p+u*w+norm*h for w,h in profile])
        for a,b in zip(rows,rows[1:]):
            for k,mat in enumerate(materials):g.face([a[k-1],a[k],b[k],b[k-1]],mat)
        g.face(rows[0][::-1],cap);g.face(rows[-1],cap)
    # A low wedge cups the liner on its rear edge. The forward bevel exposes the diffuser through the glass.
    skin=[(-.015,-.008),(.015,-.008),(.015,.0038),(.012,.0065),(-.012,.0065),(-.015,.0038)]
    extrusion(0,length,skin,['CabSatin','Graphite','CabSatin','Steel','Graphite','Steel'],'CabSatin')
    # The black reveal either side of the lens remains visible even when the centre blooms.
    lens=[(-.0065,.0063),(.0065,.0063),(.0065,.0069),(.0057,.0076),(-.0057,.0076),(-.0065,.0069)]
    gaps=[length*t for t in (.32,.66,.865)]
    for a,b in zip([.018]+[x+.004 for x in gaps],[x-.004 for x in gaps]+[length-.018]):
        extrusion(a,b,lens,['CabGuideDim','Graphite','CabGuideDim','CabGuideDim','CabGuide','CabGuideDim'],'CabGuideDim')
    for a,b in [(0,.015),(length-.015,length)]:extrusion(a,b,[(-.013,.0059),(.013,.0059),(.013,.0079),(.011,.009),(-.011,.009),(-.013,.0079)],['CabSatin']*6,'CabSatin')
    # A low, louvered defog outlet replaces the round header practical. Each vane faces the glass.
    ux=V((side,0,0));v=V((0,-1,0));n=V((0,0,-1))
    def q(x,y,z):
        probe=V((side*(.231+x),-.112-y,1.34))
        hit,normal,_,_=wall.ray_cast(bl(probe),V((0,0,1)),.40)
        assert hit is not None
        normal=bl(normal)
        if normal.z>0:normal=-normal
        return bl(hit)+normal*(.004+z)
    outline=[(-.092,-.019),(.092,-.019),(.104,-.008),(.104,.008),(.092,.019),(-.092,.019),(-.104,.008),(-.104,-.008)]
    if ux.cross(v).dot(n)<0:outline.reverse()
    back=[q(x,y,-.015) for x,y in outline];front=[q(x,y,.0005) for x,y in outline]
    wrap(back,front);g.face(front,'Steel')
    g.face([q(.93*x,.78*y,.0012) for x,y in outline],'Rubber')
    for i in range(11):
        x=(i-5)*.0156
        blade=[q(x-.003,-.010,.002),q(x+.0008,-.010,.0044),q(x+.006,.010,.0044),q(x+.002,.010,.002)]
        if ux.cross(v).dot(n)<0:blade.reverse()
        g.face(blade,'Steel')
add_batch(cab,'Recessed LED and demister')
print('RIBBON READY removed',len(fs),'tube and clip faces',flush=True)
