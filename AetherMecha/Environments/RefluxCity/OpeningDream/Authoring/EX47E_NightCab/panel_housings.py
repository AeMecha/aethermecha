"""Fold panel-shaped shells up to the original roof, around the four studs on each console."""
from mathutils.bvhtree import BVHTree
old_rack=cab.vertex_groups['Overhead console'].index
rack_ids={v.index for v in cab.data.vertices if any(a.group==old_rack and a.weight>.4 for a in v.groups)}
tub=BVHTree.FromPolygons([v.co for v in cab.data.vertices],
    [p.vertices[:] for p in cab.data.polygons if not all(i in rack_ids for i in p.vertices)])
g=Batch()
def face_towards(points,outward,mat):
    p=list(map(V,points))
    if (p[1]-p[0]).cross(p[2]-p[0]).dot(outward)<0:p.reverse()
    g.face(p,mat)

def folded_band(a,b,centre,mat):
    for i in range(len(a)):
        points=[a[i-1],a[i],b[i],b[i-1]]
        face_towards(points,sum(points,V())/4-centre,mat)

for hand in (-1,1):
    origin=V((hand*.239,-.346,1.478))
    n=V((-hand*.45,.38,-.81)).normalized()
    across=V((1.,0,-hand*.45/.81)).normalized()
    front=n.cross(across).normalized()
    def back_of_panel(x,y):
        return origin+across*x+front*y-n*.012
    def surface(x,y,t):
        p=back_of_panel(x,y)
        # Ray starts below the lining so the short, high corner terminates inside its roof flange.
        h=tub.ray_cast(mesh_space(V((p.x,p.y,1.410))),V((0,0,1)),.31)[0]
        assert h is not None,(hand,x,y)
        p.z=p.z+(max(p.z+.002,h.z+.0006)-p.z)*t
        return p
    # The cheeks have the same cant and clipped corners as the removable instrument cassette.
    hw=.112;hd=.0555;ch=.008
    xy=[(-hw+ch,-hd),(hw-ch,-hd),(hw,-hd+ch),(hw,hd-ch),(hw-ch,hd),(-hw+ch,hd),(-hw,hd-ch),(-hw,-hd+ch)]
    def ring(t,k):return [surface(x*k,y*k,t) for x,y in xy]
    bands=[(0.,.975),(.022,1.),(.058,1.),(.073,.981),(.094,.981),(.107,.995),(.71,.995),(.96,.99),(1.,.983)]
    rings=[ring(t,k) for t,k in bands]
    centre=surface(0,0,.5)
    for i,material_key in enumerate(['Graphite','Steel','Graphite','Rubber','Steel','Graphite','Graphite','Steel']):
        folded_band(rings[i],rings[i+1],centre,material_key)
    face_towards(rings[-1],V((0,0,1)),'Graphite')
    # A service cover on the forward face. A broken edge and small, recessed fasteners catch the cab light.
    def fascia(v,t,depth=0.):
        p=surface(hand*v,hd*.995,t)
        return p+V((0,-depth,0))
    plate=[(-.088,.24),(-.081,.17),(.084,.17),(.094,.23),(.094,.75),(.085,.82),(-.075,.82),(-.088,.70)]
    face_towards([fascia(x,t,.0014) for x,t in plate],V((0,-1,0)),'CabSatin')
    for x,t in [(-.071,.30),(.079,.71)]:
        p=fascia(x,t,.0015)
        tube(p,p+V((0,-.0014,0)),.0047,'Graphite',16)
        tube(p+V((0,-.0014,0)),p+V((0,-.0019,0)),.0026,'Steel',6)
    for j in range(3):
        x=.019+j*.015
        cuts=[(x-.002,.32),(x+.002,.32),(x+.015,.62),(x+.011,.62)]
        face_towards([fascia(v,t,.0021) for v,t in cuts],V((0,-1,0)),'Rubber')
    # An inset indexing dash locates the outer release in low light.
    face_towards([fascia(v,t,.0021) for v,t in [(-.057,.375),(-.033,.375),(-.033,.405),(-.057,.405)]],V((0,-1,0)),'CabGuideDim')

# Two close-fitting cast sleeves leave the swivel bearings and the terminal's ball joint accessible.
terminal=V((.372,-.505,1.125))
panel_x=V((-.885,-.466,0)).normalized()
panel_y=V((.135,-.257,.957)).normalized()
pivot=terminal-panel_x.cross(panel_y).normalized()*.046
elbow=V((.465,-.583,1.063))
for a,b,r in [(V((.543,-.551,1.045)),elbow,.021),(elbow,pivot,.018)]:
    axis=(b-a).normalized();right=axis.cross(V((0,0,1))).normalized();up=right.cross(axis)
    p=a+axis*.023;q=b-axis*.026
    profile=[(-.65,-1.),(.65,-1.),(1.,-.65),(1.,.65),(.65,1.),(-.65,1.),(-1.,.65),(-1.,-.65)]
    rows=[]
    for t,k in [(0.,1.03),(.10,1.16),(.15,1.16),(.19,1.11),(.84,1.09),(.91,1.13),(1.,1.02)]:
        rows.append([p.lerp(q,t)+(right*x+up*y)*r*k for x,y in profile])
    for i,mat in enumerate(['Graphite','Steel','Graphite','Steel','Graphite','Steel']):
        folded_band(rows[i],rows[i+1],(p+q)*.5,mat)
    face_towards(rows[0],-axis,'Graphite');face_towards(rows[-1],axis,'Graphite')
add_batch(cab,'Cockpit panel fairings')
print('FITTED TWO OVERHEAD ENCLOSURES AND TERMINAL LINK COVERS')
