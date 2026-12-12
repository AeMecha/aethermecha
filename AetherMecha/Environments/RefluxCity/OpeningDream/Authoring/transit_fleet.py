"""Build the trains and service vehicles in their original track coordinates (metres)."""
from pathlib import Path
root = Path(__file__).resolve().parents[1]
shared = (root.parent/'DreamsTunnel/Authoring/tunnel.py').read_text()
exec(shared[:shared.index('def arch(')])
out = root/'Source'
import sys
sys.path.insert(0,str(root/'Authoring'))
from bubble_cab import build_cab,helmet
from collections import defaultdict
from mathutils import Vector
class FleetBatch(Batch):
    def __init__(self):
        super().__init__()
        self.curved=set()
    def save(self,name):
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata(self.v,[],self.faces);mesh.update()
        for m in self.materials:mesh.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
        mesh.polygons.foreach_set('material_index',self.mi)
        mesh.uv_layers.new().data.foreach_set('uv',[n for pair in self.uv for n in pair])
        around=defaultdict(list)
        for p in mesh.polygons:
            if p.index in self.curved or self.materials[p.material_index]=='ShaftBasalt':
                p.use_smooth=True
                for i in p.vertices:around[tuple(round(v,5) for v in self.v[i])].append(p.normal.copy())
        normals=[]
        for p in mesh.polygons:
            for i in p.vertices:
                n=p.normal.copy()
                if p.use_smooth:
                    for adj in around[tuple(round(v,5) for v in self.v[i])]:
                        if p.normal.dot(adj)>.41:n+=adj
                normals.append(n.normalized())
        mesh.normals_split_custom_set(normals)
        obj=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(obj)
        bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj
        bpy.ops.export_scene.fbx(filepath=str(out/(name+'.fbx')),use_selection=True,object_types={'MESH'},bake_anim=False,axis_forward='-Y',axis_up='Z',mesh_smooth_type='FACE')
        bpy.data.objects.remove(obj,do_unlink=True);bpy.data.meshes.remove(mesh)
# Cross sections share shoulders and roof curves. Each cab narrows and sweeps
# back independently, while the vestibule retains its full boarding envelope.
section = [(-.84,.53),(.84,.53),(.96,.61),(1.,.78),(1.,1.02),(1.,1.44),
           (1.,2.43),(.987,2.58),(.95,2.73),(.87,2.89),(.72,3.01),
           (.42,3.09),(0.,3.12),(-.42,3.09),(-.72,3.01),(-.87,2.89),
           (-.95,2.73),(-.987,2.58),(-1.,2.43),(-1.,1.44),(-1.,1.02),(-1.,.78),(-.96,.61)]
def carriage(mid,half,width,lead,tail,board,paint):
    cab=min(1.13,half*.21)
    stations=sorted(set([-half+cab if tail else -half,-half+cab,-.84,.84,half-cab,half-cab if lead else half]))
    def nose(z,yn):
        belt=.33-.82*max(0.,z-1.49)-.52*max(0.,1.1-z)
        return belt-.28*abs(yn)**2.6
    def point(x,y,z):
        end=(lead and x>0) or (tail and x<0)
        taper=max(0.,(abs(x)-half+cab)/cab) if end else 0.
        zz=z-.33*taper*max(0.,(z-.95)/2.17)
        return mid+x+(1 if x>0 else -1)*taper*nose(zz,y),width*y*(1.-.21*taper),zz
    shell_start=len(g.faces)
    for a,b in zip(stations,stations[1:]):
        for j,(y,z) in enumerate(section):
            yy,zz=section[(j+1)%len(section)]
            if board and a==-.84 and b==.84 and min(y,yy)<-.98 and min(z,zz)>=1.02 and max(z,zz)<=2.58:continue
            mat='TrainNickel' if min(z,zz)>=2.58 or .77<min(z,zz)<1.01 else paint if min(z,zz)>=.75 else 'RailSkirt'
            g.face([point(a,y,z),point(a,yy,zz),point(b,yy,zz),point(b,y,z)],mat)
    g.curved.update(range(shell_start,len(g.faces)))
    for sign in [-1,1]:
        x=sign*half
        ring=[point(x,y,z) for y,z in section]
        if not (lead if sign>0 else tail):
            g.face(ring if sign>0 else ring[::-1],paint)
            continue
        face=mid+x
        body_ring=[point(sign*(half-cab),y,z) for y,z in section]
        build_cab(g,face,sign,width,cab,body_ring,box,tube,cable,sprung=board and sign>0)
        # Number box on the roof behind the pressure flange.
        dx=face-sign*(cab+.17)
        box((dx,0,3.19),(.44,1.22,.27),'RailSkirt')
        pts=[(dx+sign*.223,sign*y,z) for y,z in [(-.55,3.10),(.55,3.10),(.55,3.29),(-.55,3.29)]]
        g.face(pts,'RailDestination' if board else 'BranchBlind' if half<4. else 'ExpressBlind',[(1,0),(0,0),(0,1),(1,1)])
    inner=half-cab-.12
    centers=[inner*k/3.25 for k in (-2.8,-1.83,-.86,.12,1.10,2.08,3.0)]
    for side in [-1,1]:
        for idx,xx in enumerate(centers):
            if board and side<0 and abs(xx)<1.46:continue
            wid=(inner*.23)*.95
            x=mid+xx;y=side*(width+.012)
            def window(half_w,lo,hi,offset,mat):
                rr=.115
                points=[]
                for hx,cz,start in [(half_w-rr,hi-rr,0),(-half_w+rr,hi-rr,90),(-half_w+rr,lo+rr,180),(half_w-rr,lo+rr,270)]:
                    for k in range(5):
                        ang=math.radians(start+22.5*k)
                        points.append((x+hx+rr*cos(ang),y+offset*side,cz+rr*sin(ang)))
                if side>0:points.reverse()
                g.face(points,mat,[(.5+(p[0]-x)/(2*half_w),(p[2]-lo)/(hi-lo)) for p in points])
            window(wid*.5+.055,1.49,2.465,.013,'RailSkirt')
            window(wid*.5,1.55,2.405,.026,'CabGlass' if idx%5==1 else 'SaloonPane')
            if idx%3==0:box((x+.18*wid,y+side*.044,1.97),(.042,.031,.83),'Iron')
        for lo,hi in [(-inner,-.87),(.87,inner)]:
            xx=mid+(lo+hi)*.5
            for z,rise,mat in [(1.27,.11,'TrainNickel'),(1.19,.018,'Brass'),(2.51,.043,'TrainNickel')]:
                box((xx,side*(width+.014),z),(hi-lo,.032,rise),mat)
        if board:
            for dx in [-.91,.91]:
                box((mid+dx,side*(width-.019),1.84),(.071,.10,1.65),'Brass')
            if side>0:
                box((mid,side*(width+.013),1.81),(1.64,.045,1.63),paint)
            else:box((mid,-width+.20,.98),(1.7,.52,.12),'Iron')
    box((mid,0,.95),(half*1.86,width*1.88,.13),'RailRoof')
    if board:
        # The far wall is visible from the platform during the dwell.
        for dx in [-.59,.59]:
            box((mid+dx,.96,1.94),(.94,.056,.87),'SaloonPane')
        box((mid,.86,2.57),(1.83,.17,.079),'RailBand')
    for side in [-1,1]:
        box((mid+side*half*.48,.65,1.18),(half*.65,.44,.22),'Oxide')
        tube((mid+side*1.1,.62,1.),(mid+side*1.1,.62,2.70),.025,'Brass',9)
    for dx in [-half*.62,half*.62]:
        box((mid+dx,0,.53),(1.68,1.68,.42),'RailSkirt')
        for axle in [-.51,.51]:
            for sgn in [-1,1]:
                x=mid+dx+axle
                tube((x,sgn*.79,.37),(x,sgn*.99,.37),.353,'Iron',24)
                tube((x,sgn*.996,.37),(x,sgn*1.023,.37),.169,'Oxide',20)
        for sgn in [-1,1]:
            cable([(mid+dx-.81,sgn*1.03,.51),(mid+dx-.52,sgn*1.05,.38),(mid+dx+.53,sgn*1.05,.38),(mid+dx+.80,sgn*1.03,.51)],.08,'RailSkirt',9)
    # Raised ventilators, close-spaced louvers and shielded conduit catch the station light.
    for dx in [-half*.45,half*.37]:
        box((mid+dx,0,3.11),(1.75,1.10,.18),'RailSkirt')
        for k in range(10):box((mid+dx-.73+k*.16,0,3.216),(.061,.90,.079),'Iron')
    cable([(mid-half*.75,.54,3.04),(mid-half*.58,.61,3.15),(mid+half*.58,.61,3.15),(mid+half*.75,.54,3.04)],.045,'Brass',10)
def bellows(x):
    for k in range(7):
        xx=x+(k-3)*.087
        ring=[(xx,y*1.11,1.02+(z-.53)*.70) for y,z in section]
        cable(ring+[ring[0]],.066,'RailSkirt',8)
    box((x,0,1.62),(.74,1.97,1.22),'Cable')
for name,board,paint in [('Local',True,'TrainLivery'),('Express',False,'TrainLivery')]:
    g=FleetBatch()
    for i in range(3):
        carriage((i-1)*11.,5.17,1.42,i==2,i==0,board,paint)
        if i<2:bellows((i-1)*11.+5.50)
    g.save('SM_Fleet_'+name)
for label,lead,tail in [('Branch',True,False),('BranchCoach',False,False),('BranchTail',False,True)]:
    g=FleetBatch();carriage(0,3.90,1.10,lead,tail,False,'TrainLivery');g.save('SM_Fleet_'+label)
# The narrow gallery trolley has an open tool deck and a separate sheltered driving position.
g=FleetBatch()
box((0,0,.52),(3.88,1.61,.48),'RailOxide')
for xx in [-1.30,1.29]:
    for side in [-1,1]:tube((xx,side*.60,.29),(xx,side*.82,.29),.285,'Iron',20)
for x in [.19,1.54]:
    for y in [-.69,.69]:tube((x,y,.77),(x-.14,y,2.22),.061,'Brass',10)
box((.76,0,2.25),(1.97,1.6,.14),'RailRoof');box((1.51,0,1.03),(.37,1.52,.61),'RailEnamel')
for y in [-.55,.55]:tube((1.70,y,1.09),(1.78,y,1.09),.115,'IceLamp',16)
box((.59,0,.98),(.65,.58,.26),'Cable')
for x in [-1.34,-.66]:
    tube((x,-.49,1.02),(x,.49,1.02),.32,'Oxide',18)
    for yy in [-.35,.35]:tube((x,yy,1.02),(x,yy+.07,1.02),.345,'Brass',18)
g.save('SM_Fleet_Trolley')
g=FleetBatch()
for x in [-1.40,1.40]:
    for y in [-1.18,1.18]:
        tube((x,y,0),(x,y,3.13),.105,'Iron',12)
        cable([(x,y,.16),(x,y,2.85),(x*.66,y*.65,3.44)],.055,'Brass',8)
for z in [.18,2.91]:box((0,0,z),(3.10,2.64,.29),'RailOxide')
for y in [-1.17,1.17]:
    for j in range(7):
        x=-1.34+j*.40;tube((x,y,.36),(x+.36,y,1.78),.034,'Iron',8)
    tube((-1.40,y,1.65),(1.40,y,1.65),.063,'Brass',10)
for x in [-.70,.68]:box((x,0,.77),(1.08,1.57,.94),'RailSkirt')
box((0,-1.35,2.95),(1.1,.11,.105),'Amber');g.save('SM_Fleet_Lift')

# A short rib of rock projects through the eastern roof above the track.
from mathutils import noise
g=FleetBatch();rng.seed(921)
rings=[]
for j in range(16):
    x=14.9+3.4*j/15.
    ring=[]
    for k in range(73):
        a=pi*k/72
        v=V((x*.88,3.9*cos(a),3.9*sin(a)));fault=noise.fractal(v,1.,2.,3)
        radius=3.97+.14*sin(a*4.1+x*.37)+.22*fault
        ring.append((x+.094*fault,56.5+radius*cos(a),-44.0+radius*sin(a)))
    rings.append(ring)
# Both skins have thickness and continue down into the piers. The rock is keyed
# into a dark backing. Its exposed end has an inset row of hand-laid arch stones.
def stone_face(pts,mat):
    g.face(pts,mat)
outer=[]
for j,ring in enumerate(rings):
    row=[]
    for k,(x,y,z) in enumerate(ring):
        radius=1.25+.047*sin(k*.13+j*.12)+.033*cos(k*.08-j*.36)
        row.append((x+.13*sin(k*.14+j*.19),56.5+radius*(y-56.5),-44.+radius*(z+44.)))
    outer.append(row)
for inside,layers in [(True,rings),(False,outer)]:
    for a,b in zip(layers,layers[1:]):
        for k in range(72):
            p,q,r,s=a[k],b[k],b[k+1],a[k+1]
            ids=[p,q,r,s] if inside else [s,r,q,p]
            stone_face(ids[:3],'ShaftBasalt');stone_face([ids[0],ids[2],ids[3]],'ShaftBasalt')
for ring,rim,sign in [(rings[0],outer[0],-1),(rings[-1],outer[-1],1)]:
    for k in range(72):
        face=[ring[k],ring[k+1],rim[k+1],rim[k]]
        stone_face(face if sign<0 else face[::-1],'ShaftBasalt')
        p=V(ring[k]);q=V(ring[k+1]);cp=V(rim[k]);cq=V(rim[k+1]);lift=V((sign*.031,0,0))
        lip=[p.lerp(q,.035)+lift,p.lerp(q,.965)+lift,q.lerp(cq,.16)+lift,p.lerp(cp,.16)+lift]
        stone_face(lip if sign<0 else lip[::-1],'RailSkirt')
    for k in [0,72]:
        p=V(ring[k]);q=V(rim[k]);factor=1 if p.y>56.5 else -1
        down=V((0,0,-2.86));inset=V((0,factor*.37,.08))
        xy=[p,q,q+down+inset,p+down+inset]
        stone_face(xy if (sign*factor>0) else xy[::-1],'ShaftBasalt')
for k in [0,72]:
    for a,b in zip(rings,rings[1:]):
        p=V(a[k]);q=V(b[k]);v=V((0,.28 if p.y>56.5 else -.28,-2.86))
        face=[p,q,q+v,p+v]
        stone_face(face if k==0 else face[::-1],'ShaftBasalt')
g.save('SM_Fleet_RockArch')

# Service cabin fits the existing hoist guides and has a closed passenger gate.
g=FleetBatch()
for z,w,d,h in [(.19,3.76,3.42,.34),(2.92,3.78,3.45,.24)]:
    box((0,0,z),(w,d,h),'RailRoof')
for x in [-1.75,1.75]:
    for y in [-1.60,1.60]:
        tube((x,y,.20),(x,y,2.97),.116,'RailOxide',14)
    cable([(x,0,2.94),(x,0,3.22),(x*.68,0,3.44)],.079,'Brass',10)
for side in [-1,1]:
    y=side*1.63
    for j in range(2):
        x=(j-.5)*1.66
        box((x,y,1.03),(1.59,.12,1.49),'RailEnamel')
        box((x,y,2.13),(1.58,.085,.83),'CabGlass')
        box((x,y,2.58),(1.6,.15,.105),'Brass')
        for k in range(3):box((x+(k-1)*.43,y+side*.085,2.17),(.029,.033,.79),'RailSkirt')
    for x in [-1.76,1.76]:box((x,0,1.61),(.11,3.1,2.48),'RailOxide')
    box((0,y+side*.06,2.80),(.98,.075,.10),'IceLamp')
g.save('SM_Fleet_ServiceCabin')

# The close platform uses continuous aged floor plating and a fine joint grid.
g=FleetBatch()
for j in range(20):
    for k in range(3):
        x=-22.8+j*2.40;y=50.43+k*1.76
        box((x,y,-44.566),(2.389,1.749,.046),'TreadSteel')
for y in [54.47,54.57]:
    box((0,y,-44.530),(47.90,.025,.018),'RailBand')
g.save('SM_Fleet_BoardingDeck')

g=FleetBatch()
for x in [-11.,0.,11.]:
    box((x,0,1.80),(.825,.13,1.82),'TrainLivery')
    box((x,-.079,2.035),(.561,.032,.688),'RailSkirt')
    pane=[(x+a,-.101,z) for a,z in [(-.247,1.75),(.247,1.75),(.247,2.32),(-.247,2.32)]]
    g.face(pane,'SaloonPane',[(0,0),(1,0),(1,1),(0,1)])
    for y in [-.344,.344]:
        tube((x+y,-.085,1.31),(x+y,-.085,1.60),.015,'Brass',8)
    box((x,-.082,1.23),(.812,.029,.057),'RailBand')
g.save('SM_Fleet_Doors')

g=FleetBatch();helmet(g,tube,cable);g.save('SM_Fleet_PilotHelmet')
