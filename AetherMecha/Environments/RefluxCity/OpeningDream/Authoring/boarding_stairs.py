"""Fit Grab3D's steel stair to the service bay. All coordinates are landing-local metres."""
import math
import bpy
from mathutils import Vector

CENTER=.60
TOP=1.597
FLOOR=-.003
EDGE=-.470
LEFT,RIGHT=-.13,1.24
FRONT=-1.54
def station_point(p):
    # The low end opens toward the service aisle. The inner edge of the deck faces the cab.
    x,y,z=p;return (x,-1.55-y,z)

def flight(g,donor):
    before=set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(donor))
    objects=set(bpy.data.objects)-before
    for ob in objects:
        if ob.type!='MESH':continue
        mesh=ob.data
        original=[ob.matrix_world@v.co for v in mesh.vertices]
        def resize(p):
            x,d,h=p.x,-p.y,p.z
            # Keep real-height handrails above the shallower flight. The floor of each tread stays horizontal.
            above=h-(1.50-d)/1.20
            extra=.36*max(0.,above-.16) if abs(x)>.54 else 0.
            return station_point((CENTER+x,1.04+d,FLOOR+.64*h+extra))
        pos=[resize(v) for v in original]
        for poly in mesh.polygons:
            ids=list(poly.vertices)
            p=sum((original[j] for j in ids),Vector())/len(ids)
            d,h=-p.y,p.z;above=h-(1.50-d)/1.20
            if abs(p.x)>.540:
                mat='Ochre' if above>.75 else 'RailOxide' if above>.32 else 'RailSkirt'
            else:
                lip=1.51-.25*round(h/(2.5/12.))
                mat='Ochre' if abs(d-lip)<.034 else 'TreadSteel'
            g.face([pos[j] for j in ids],mat)
    for ob in objects:bpy.data.objects.remove(ob,do_unlink=True)

def build(g,make_box,make_tube,make_rail,donor):
    def box(p,dim,mat):make_box(station_point(p),dim,mat)
    def tube(a,b,*args):make_tube(station_point(a),station_point(b),*args)
    def rail(pts,*args):make_rail([station_point(p) for p in pts],*args)
    flight(g,donor)
    mid=(LEFT+RIGHT)/2;cy=(FRONT+EDGE)/2;width=RIGHT-LEFT;depth=EDGE-FRONT
    # The top flanges support the grating; the web and lower flanges carry its load into four posts.
    for x in (LEFT+.045,RIGHT-.045):
        box((x,cy,TOP-.093),(.021,depth,.14),'RailSkirt')
        for z in (TOP-.159,TOP-.029):box((x,cy,z),(.089,depth,.013),'Iron')
    for y in (FRONT+.034,EDGE-.035,cy):
        box((mid,y,TOP-.084),(width-.079,.066,.113),'RailSkirt')
    for j in range(31):
        x=LEFT+.026+j*(width-.052)/30
        box((x,cy,TOP-.017),(.009,depth,.034),'TreadSteel')
    for k in range(13):
        y=FRONT+.018+k*(depth-.036)/12
        box((mid,y,TOP-.010),(width,.008,.012),'Iron')
    box((mid,EDGE-.015,TOP-.008),(width,.031,.016),'Ochre')
    xs=(LEFT+.081,RIGHT-.081);ys=(FRONT+.091,EDGE-.095)
    for x in xs:
        for y in ys:
            box((x,y,FLOOR+.012),(.222,.235,.024),'RailSkirt')
            post_top=TOP-.116
            box((x,y,(FLOOR+.024+post_top)/2),(.078,.078,post_top-FLOOR-.024),'Iron')
            box((x,y,post_top-.010),(.14,.138,.023),'RailOxide')
            for ax in (-.076,.076):
                for ay in (-.079,.079):
                    tube((x+ax,y+ay,FLOOR+.024),(x+ax,y+ay,FLOOR+.040),.014,'TrainNickel',6)
    for a,b in [((xs[0],ys[0]),(xs[1],ys[0])),((xs[1],ys[0]),(xs[1],ys[1]))]:
        for low,high in ((a,b),(b,a)):
            tube((*low,.115),(*high,TOP-.21),.018,'RailSkirt',8)
    # The cab side and the flight entry are open. The outside and far edge have guards and a kick plate.
    tip=RIGHT-.07;inner=LEFT+.07;front=FRONT+.06
    for x,y in [(inner,front),(tip,front),(tip,EDGE+.02)]:
        box((x,y,TOP+.018),(.094,.098,.036),'RailSkirt')
        tube((x,y,TOP+.021),(x,y,TOP+1.036),.024,'Iron',20)
    for z,mat in [(TOP+.50,'RailOxide'),(TOP+1.036,'Ochre')]:
        rail([(inner,front,z),(tip,front,z),(tip,EDGE+.14,z)],.025,mat)
    box((tip,cy,TOP+.052),(.014,depth,.103),'RailSkirt')
    box((mid,front,TOP+.052),(width-.11,.014,.103),'RailSkirt')

    # The small transfer plate is pinned to the cab-side rim, folded down for departure.
    for y in (cy-.31,cy+.31):
        tube((LEFT-.019,y-.066,TOP-.015),(LEFT-.019,y+.066,TOP-.015),.025,'RailOxide',20)
        box((LEFT-.020,y,TOP-.252),(.032,.028,.456),'RailSkirt')
    for j in range(14):
        y=cy-.294+.588*j/13.
        box((LEFT-.021,y,TOP-.256),(.016,.011,.438),'Iron')
    for z in (TOP-.075,TOP-.265,TOP-.462):
        box((LEFT-.016,cy,z),(.033,.658,.028),'RailSkirt')

def collision(name):
    # A capsule walks on the grating tops; the narrow openings are represented by solid tread surfaces.
    shapes=[]
    for j in range(1,12):
        z=FLOOR+j*(TOP-FLOOR)/12
        shapes.append(((CENTER,1.04+1.51-.25*j-.125,z-.022),(1.08,.255,.044)))
    shapes.append((((LEFT+RIGHT)/2,(FRONT+EDGE)/2,TOP-.028),(RIGHT-LEFT,EDGE-FRONT,.056)))
    for x in (LEFT+.081,RIGHT-.081):
        for y in (FRONT+.091,EDGE-.095):shapes.append(((x,y,(TOP+FLOOR)/2),(.078,.078,TOP-FLOOR)))
    for i,(p,d) in enumerate(shapes):
        x,y,z=station_point(p);hx,hy,hz=[v/2 for v in d]
        verts=[(x+sx*hx,-y+sy*hy,z+sz*hz) for sz in (-1,1) for sx,sy in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        faces=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
        label=f'UCX_{name}_{i:02d}';mesh=bpy.data.meshes.new(label);mesh.from_pydata(verts,[],faces)
        obj=bpy.data.objects.new(label,mesh);bpy.context.collection.objects.link(obj);obj.select_set(True)
