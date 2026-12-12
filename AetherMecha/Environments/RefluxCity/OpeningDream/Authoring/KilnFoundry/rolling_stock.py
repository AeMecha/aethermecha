"""Form sheet armour around the existing Kiln Gate train, using its original carriage and cab coordinates."""
import ast,bpy,bmesh,math
from math import sin,cos,pi,tau
from mathutils import Vector as V
from pathlib import Path
here=Path(__file__).resolve().parent;root=here.parents[1];out=root/'Source/KilnFoundry'
def reuse(path,names):
    trees=[t for t in ast.parse(path.read_text()).body if getattr(t,'name',None) in names]
    assert len(trees)==len(names)
    exec(compile(ast.Module(body=trees,type_ignores=[]),str(path),'exec'),globals())
reuse(root.parent/'DreamsTunnel/Authoring/tunnel.py',{'Batch','tube','box'})
bpy.ops.wm.read_factory_settings(use_empty=True)
def mesh(name):
    global g
    m=bpy.data.meshes.new(name);m.from_pydata(g.v,[],g.faces);m.update()
    for n in g.materials:m.materials.append(bpy.data.materials.get(n) or bpy.data.materials.new(n))
    m.polygons.foreach_set('material_index',g.mi)
    uv=m.uv_layers.new(name='Panel');uv.data.foreach_set('uv',[v for p in g.uv for v in p])
    bm=bmesh.new();bm.from_mesh(m);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000008)
    for e in bm.edges:e.smooth=e.is_manifold and e.calc_face_angle(0)<.48
    bm.to_mesh(m);bm.free();obj=bpy.data.objects.new(name,m);bpy.context.collection.objects.link(obj)
    bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj
    bpy.ops.export_scene.fbx(filepath=str(out/(name+'.fbx')),use_selection=True,object_types={'MESH'},bake_anim=False,axis_forward='-Y',axis_up='Z',mesh_smooth_type='FACE')
    g=Batch()
def oriented(points,n,mat,uv=None):
    pts=list(map(V,points))
    if (pts[1]-pts[0]).cross(pts[2]-pts[0]).dot(n)<0:
        pts.reverse()
        if uv:uv=uv[::-1]
    g.face(pts,mat,uv)
def panel(points,normal,mat='Carbon',depth=.015,bevel=.009):
    n=V(normal).normalized();p=list(map(V,points))
    if (p[1]-p[0]).cross(p[2]-p[0]).dot(n)<0:p.reverse()
    mid=sum(p,V())/len(p)
    inner=[v+(mid-v).normalized()*bevel+n*.004 for v in p]
    back=[v-n*depth for v in p]
    for j in range(len(p)):
        g.face((back[j-1],back[j],p[j],p[j-1]),'Iron')
        g.face((p[j-1],p[j],inner[j],inner[j-1]),'Edge')
    g.face(inner,mat)
def screw(p,n,r):
    p,n=V(p),V(n).normalized();tube(p,p+n*.002,r,'Edge',12);tube(p+n*.002,p+n*.004,r*.64,'Iron',6)
def boxplate(x1,x2,z1,z2,y,side,mat='Carbon',cut=.05):
    n=V((0,side,0));p=[(x1+cut,z1),(x2-cut,z1),(x2,z1+cut),(x2,z2-cut),(x2-cut,z2),(x1+cut,z2),(x1,z2-cut),(x1,z1+cut)]
    panel([(x,y,z) for x,z in p],n,mat,.015,.009)
    if x2-x1>.72:
        for x,z in [(x1+.064,z1+.045),(x2-.064,z2-.045)]:screw((x,y+side*.005,z),n,.012)
def curve(points,r,mat,n=10):
    for a,b in zip(points,points[1:]):tube(a,b,r,mat,n)
g=Batch()
for mid,lef,rig in [(-11,-4.04,5.17),(0,-5.17,5.17),(11,-5.17,4.04)]:
    for s in [-1,1]:
        y=s*1.42
        for a,b in [(lef+.035,-.96),(.96,rig-.035)]:
            count=max(2,round((b-a)/1.32))
            for j in range(count):
                lo=mid+a+(b-a)*j/count+.012;hi=mid+a+(b-a)*(j+1)/count-.012
                boxplate(lo,hi,.823,1.16,y+s*.024,s,'Carbon' if j%3 else 'Graphite')
                boxplate(lo,hi,1.335,1.479,y+s*.021,s,'Graphite',.023)
                if j==0 or j==count-1:
                    # Safety enamel applied directly to the top lip of the service hatch.
                    boxplate(lo+.08,min(hi-.06,lo+.79),1.052,1.129,y+s*.034,s,'Hazard',.012)
            # Diffused amber lightguide and a dark rubber bed. Ends stop short of door jambs.
            x1=mid+a+.02;x2=mid+b-.02
            curve([(x1,y+s*.026,2.466),(x2,y+s*.026,2.466)],.024,'Iron')
            curve([(x1+.02,y+s*.043,2.466),(x2-.02,y+s*.043,2.466)],.011,'LED',12)
        # Separate stampings turn up the curved roof; their facets pick up blue station light.
        count=round((rig-lef)/1.55)
        for j in range(count):
            lo=mid+lef+(rig-lef)*j/count+.014;hi=mid+lef+(rig-lef)*(j+1)/count-.014
            if hi>mid-.91 and lo<mid+.91:continue
            profile=[(1.407,2.585),(1.365,2.717),(1.246,2.895),(1.029,3.024)]
            for k,((a,z),(b,zz)) in enumerate(zip(profile,profile[1:])):
                n=V((0,s*(zz-z),a-b)).normalized()
                corners=[(lo+(k*.018),s*a,z),(hi-(k*.014),s*a,z),(hi-(k+1)*.014,s*b,zz),(lo+(k+1)*.018,s*b,zz)]
                panel(corners,n,'Graphite' if j%3==0 else 'Carbon',.017,.012)
        # The door header carries its own isolated LED. The doors are free to move beneath it.
        box((mid,s*1.425,2.903),(1.60,.044,.018),'LED')
for sign in [-1,1]:
    face=16.17*sign
    def pos(depth,y,z):return V((face+sign*depth,y,z))
    # Intersect each radius with the existing body, then follow the same taper as the steel pressure collar.
    shell=[(-.84,.53),(.84,.53),(.96,.61),(1.,.78),(1.,2.43),(.987,2.58),(.95,2.73),(.87,2.89),(.72,3.01),(.42,3.09),(0.,3.12),(-.42,3.09),(-.72,3.01),(-.87,2.89),(-.95,2.73),(-.987,2.58),(-1.,2.43),(-1.,.78),(-.96,.61)]
    def collar(a,t):
        cy,cz=cos(a),sin(a)
        for (y,z),(by,bz) in zip(shell,shell[1:]+shell[:1]):
            y,by=y*1.42,by*1.42;z,bz=z-1.79,bz-1.79
            ey,ez=by-y,bz-z;det=cy*ez-cz*ey
            if abs(det)<1e-7:continue
            radius=(y*ez-z*ey)/det
            if radius>0 and -.00001<=(y*cz-z*cy)/det<=1.00001:break
        else:raise ValueError(a)
        return pos(-1.0857+.19*t,cy*(radius*(1-t)+1.42*.972*t+.016),1.79+cz*(radius*(1-t)+1.24*t+.016))
    for i in range(32):
        a0=(i+.05)*tau/32;a1=(i+.95)*tau/32;a=(a0+a1)/2
        n=V((.43*sign,cos(a),sin(a))).normalized()
        panel([collar(b,t) for b,t in [(a0,.02),(a1,.02),(a1,.91),(a0,.91)]],n,'Graphite' if i%3 else 'Carbon',.013,.008)
        screw(collar(a,.52)+n*.007,n,.010)
        if i in (1,2,12,13,17,18,28,29):
            panel([collar(b,t)+n*.009 for b,t in [(a0+.012,.14),(a1-.012,.14),(a1-.012,.63),(a0+.012,.63)]],n,'Hazard',.005,.003)
    # The lightguide sits outboard of the rubber pressure seal and clears both headlight pods.
    for a0,a1 in [(14,73),(81,99),(107,166),(198,244),(296,342)]:
        pts=[pos(-.847,1.423*cos(math.radians(a)),1.79+1.281*sin(math.radians(a))) for a in [a0+(a1-a0)*i/18 for i in range(19)]]
        curve(pts,.018,'Iron');curve([p+V((sign*.019,0,0)) for p in pts],.011,'LED',12)
mesh('SM_KG_Armour')
# Workstation axes. Horizontal U points to the conductor's right, V runs toward the top of the dial.
g=Batch()
for hand,bank in [(-1,'Brake'),(1,'Traction')]:
    origin=V((-.69,hand*.76,1.78));U=V((-.94*hand,.34,0)).normalized()
    N=V((-.16,-hand*.63,.76)).normalized();U=(U-N*N.dot(U)).normalized();Vup=N.cross(U).normalized()
    if Vup.z<0:Vup=-Vup
    def at(x,y,h=0):return origin+U*x+Vup*y+N*h
    W=.485;H=.250
    rect=[(-.50,-.41),(-.46,-.50),(.46,-.50),(.50,-.41),(.50,.42),(.46,.50),(-.46,.50),(-.5,.42)]
    deck=[at(x*(W+.045),y*(H+.042),-.006) for x,y in rect]
    panel(deck,N,'Carbon',.048,.008)
    # Heel-mounted cast brackets and harness rise from the floor below the bench.
    for v in [-.16,.16]:
        a=at(v,0,-.050);base=V((a.x,hand*.775,1.04))
        tube(base,a,.032,'Iron',20);tube(base,base+V((0,0,.026)),.067,'Edge',12)
    # UV orientation is explicit from the pilot's side of each bank.
    # In Unreal (+X train forward), a driver looks ahead with +Y to the right.
    right=V((0,1,0));screenright=N.cross(Vup)
    if U.dot(screenright)<0:U=-U
    coords=[(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]
    oriented([at(x*W,y*H,.003) for x,y in coords],N,bank,[(0,0),(1,0),(1,1),(0,1)])
    for j,(cx,angle) in enumerate([(268,237),(756,288)]):
        p=at((cx/1024.-.5)*W,(.5-267/512.)*H,.006)
        # Raised dial bezels and needle hubs shelter the moving luminous scales in the atlas.
        for i in range(48):
            a=i*tau/48;b=(i+1)*tau/48
            tube(p+U*(.068*cos(a))+Vup*(.068*sin(a)),p+U*(.068*cos(b))+Vup*(.068*sin(b)),.0038,'Edge',8)
        tube(p,p+N*.005,.006,'Iron',20)
    for x in [-.5,.5]:
        for y in [-.5,.5]:screw(at(x*W,y*H,.006),N,.0048)
# The interlocks repeat on visible aft bulkhead shoulders; a standing maintainer can reach them from the saloon.
for s in [-1,1]:
    p=V((-1.449,s*.70,1.94));U=V((0,1,0));up=V((0,0,1));n=V((1,0,0));w=.49;h=.245
    def at(x,y,d):return p+U*x+up*y+n*d
    panel([at(x*(w+.03),y*(h+.032),.001) for x,y in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]],n,'Graphite',.050,.008)
    coords=[(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]
    oriented([at(x*w,y*h,.007) for x,y in coords],n,'Interlocks',[(1,0),(0,0),(0,1),(1,1)])
    for j in range(6):
        x=(.5-(55+(j%3)*311+144)/1024.)*w;y=(.5-(102+(j//3)*140+76)/512.)*h
        box(at(x,y,.011),(.012,.076,.016),'Iron');box(at(x,y,.018),(.004,.055,.009),'PilotAmber' if j in (0,4) else 'PilotGreen')
mesh('SM_KG_Instruments')
# A small painted works plate takes the train number on each side of the lead car.
g=Batch()
for s in [-1,1]:
 x=12.7;y=s*1.455;z=.973;w=.77;h=.177;n=V((0,s,0))
 points=[(x+u*w,y,z+v*h) for u,v in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]]
 oriented(points,n,'Stamp',[(1,0),(0,0),(0,1),(1,1)] if s<0 else [(0,0),(1,0),(1,1),(0,1)])
mesh('SM_KG_WorksPlate')
print('ROLLING STOCK READY')
