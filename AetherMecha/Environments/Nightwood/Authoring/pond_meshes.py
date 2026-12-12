"""Shape the basin and waterline, then grow branching, bioluminescent tendrils through it."""
import bpy, json, math, random, sys
from math import cos, sin, pi
from pathlib import Path
from mathutils import Vector
authoring = Path(__file__).resolve().parent
sys.path.insert(0, str(authoring))
from woodland import Geometry, height
from pond_layout import WATER_Z, rim, bed

bpy.ops.wm.read_factory_settings(use_empty=True)

def blender(p):
    return Vector((p[0]/100, -p[1]/100, p[2]/100))

floor = Geometry()
# Keep the glade's existing 80 cm grid and stitch in finer rows and columns at the bank.
def axis(start, stop):
    return sorted({i*80 for i in range(-52,53)} | set(range(start,stop+1,12)))

xs, ys = axis(-550,670), axis(-885,-110)
for y in ys:
    for x in xs:
        floor.v.append(blender((x,y,bed(x,y,100*height(x/100,-y/100)))))
for j in range(len(ys)-1):
    for i in range(len(xs)-1):
        k = j*len(xs)+i
        ids = (k,k+len(xs),k+len(xs)+1,k+1)
        floor.polygon(ids, 'Litter', [(floor.v[n].x/2.7,floor.v[n].y/2.7) for n in ids])
floor.write('SM_NW_PondFloor')
surface = Geometry()
surface.v = [blender((70,-495,WATER_Z))]
for i in range(160):
    x,y = rim(i*2*pi/160, 1.045)
    surface.v.append(blender((x,y,WATER_Z)))
for i in range(160):
    ids = (0,1+(i+1)%160,1+i)
    surface.polygon(ids, 'PondWater', [(surface.v[n].x/3,surface.v[n].y/3) for n in ids])
surface.write('SM_NW_PondMirror')

vines = Geometry()
glow = []
up = Vector((0,0,1))
def stem(points, thickness, seed):
    path = [Vector(p) for p in points]
    taper = [thickness*(.105+.895*(1-i/(len(path)-1))**.72) for i in range(len(path))]
    vines.tube([blender(p) for p in path], [v/100 for v in taper], 'Sheath', sides=9, phase=seed)
    for j, material in enumerate(('Iris','PondFilament')):
        rail = []
        prev = Vector((cos(seed),sin(seed),.07))
        for i,p in enumerate(path):
            tangent=(path[min(i+1,len(path)-1)]-path[max(0,i-1)]).normalized()
            side=(prev-tangent*tangent.dot(prev)).normalized()
            if side.length < .1: side = tangent.cross(up).normalized()
            prev=side
            ang=seed + j*2.7 + 2.5*i/(len(path)-1)
            rail.append(p+taper[i]*(side*cos(ang)+tangent.cross(side)*sin(ang)))
        vines.tube([blender(p) for p in rail], [max(.002, v*.0048) for v in taper], material, sides=6)
        glow.append([[round(p.x,3),round(p.y,3),round(p.z,3),max(.32,round(w*.51,3))]
                     for p,w in zip(rail,taper)])

def wet_leaf(base, direction, length, width, twist):
    # Rib, lamina and a fine leading edge share the same curved surface.
    d = direction.normalized()
    side = d.cross(up).normalized()
    normal = side.cross(d).normalized()
    wide = side*cos(twist)+normal*sin(twist)
    face_n = wide.cross(d).normalized()
    rings=[];rib=[];margin=[]
    for i in range(11):
        t=i/10
        center=base+d*(length*t)+up*length*(.18*sin(pi*t)-.26*t*t)
        radial=width*max(.007,sin(pi*t)**.86)*(.84+.22*t)
        ring=[]
        for offset in (-1.,0.,1.):
            p=center+wide*(offset*radial)-face_n*(abs(offset)*radial*.31)
            ring.append(len(vines.v))
            vines.v.append(blender(p))
            if offset==1.: margin.append(p)
        rib.append(center+.10*face_n)
        rings.append(ring)
    for j in range(len(rings)-1):
        for k in range(2):
            vines.polygon((rings[j][k],rings[j+1][k],rings[j+1][k+1],rings[j][k+1]),
                          'WaterLeaf',[(k/2,j/10),(k/2,(j+1)/10),((k+1)/2,(j+1)/10),((k+1)/2,j/10)])
    for line,thickness,mat in [(rib,.29,'PondFilament'),(margin,.20,'Iris')]:
        vines.tube([blender(p) for p in line],[max(.0007,.01*thickness*(1-j/12)) for j in range(11)],mat,sides=5)
        glow.append([[round(p.x,3),round(p.y,3),round(p.z,3),thickness] for p in line])

# Rooted arcs, curling tips and tapering side shoots, arranged in pockets of open water.
plants=[(-186,-552,101,41,.42),(-96,-650,65,29,2.85),(56,-663,132,62,2.32),
        (251,-595,97,44,-.60),(336,-482,67,36,.57),(176,-377,45,33,2.85),
        (-110,-379,52,31,-2.32)]
for index,(x,y,h,w,heading) in enumerate(plants):
    rng=random.Random(350+index)
    along = Vector((cos(heading),sin(heading),0))
    cross = Vector((-along.y,along.x,0))
    root = Vector((x,y,WATER_Z-12))
    def shoot(t):
        travel = w*(.46*sin(1.55*pi*t-.44)+.20+1.08*t*t)
        return root+along*travel + cross*(w*.33*sin(2.55*pi*t)*t) + up*(h*(t+.19*sin(pi*t)-.16*t**6))
    stem([shoot(i/60) for i in range(61)],3.5 if h>75 else 2.4,index*.9)
    for n in range(4 if h>65 else 3):
        at=.17+.145*n
        origin=shoot(at)
        a=heading+(-1 if n%2 else 1)*rng.uniform(.63,1.7)
        d=Vector((cos(a),sin(a),0))
        length=w*rng.uniform(.61,1.16)
        points=[]
        for i in range(31):
            t=i/30
            points.append(origin+d*(length*(t+.18*sin(pi*t)))+cross*(.14*w*t*t)+
                          up*(h*(.39*sin(1.12*pi*t)+.15*t) * (1.-.13*n)))
        stem(points,1.75 if n<2 else 1.33,index+n+.2)
        for j,k in enumerate((9,15,21)):
            turn=a+(-1 if (n+j)%2 else 1)*(.64+.29*rng.random())
            wet_leaf(points[k],Vector((cos(turn),sin(turn),rng.uniform(.10,.82))),
                     w*rng.uniform(.25,.49),w*rng.uniform(.048,.094),rng.uniform(-.67,.75))
    if index in (0,2,3,6):
        # A curling shoot unfurls from a node on the main stem.
        start=shoot(.58)
        radius=w*.32
        tangent=along*.78 + cross*.64
        points=[]
        for j in range(49):
            t=j/48
            a=2*pi*(1.06+.15*(index%2))*t
            points.append(start+tangent*(radius*(1.-(1.-.68*t)*cos(a)))+
                          up*(radius*(1.-.68*t)*sin(a)+h*.19*t)+cross*radius*.42*t)
        stem(points,1.33,index*.56+.47)
vines.write('SM_NW_PondVines')
(authoring.parent/'Source/pond_glow.json').write_text(json.dumps(glow,separators=(',',':')))
