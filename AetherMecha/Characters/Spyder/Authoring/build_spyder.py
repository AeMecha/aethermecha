"""Pattern Spyder on the project's VRoid humanoid. All lengths in metres."""
import bpy,addon_utils,math,random,sys,json
from math import sin,cos,pi,exp
from mathutils import Vector
from pathlib import Path
root=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(root.parent/'Chuck/Chuck.blend'))
sys.path.insert(0,str(root.parent/'Jay/ReferenceEdition/Scripts'))
import atelier as a
a.ARM=arm=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
a.ROOT=root;rng=random.Random(411);head='J_Bip_C_Head';hips='J_Bip_C_Hips';ch='J_Bip_C_UpperChest'
for ob in list(bpy.context.scene.objects):
    if ob.type=='MESH' and any(n in ob.name.lower() for n in ('waist pocket welt','waist pocket zip','norwood','clipped gray','receiver','crescent status','power cell','cell light','collar signal','status stud','reinforced upper sleeve','recess in sleeve','shoulder attachment')):
        bpy.data.objects.remove(ob,do_unlink=True)
for mat in bpy.data.materials:
    if mat.name.startswith('Chuck_'):
        key=mat.name[6:];mat.name='Spyder_'+key;a.MATERIALS[key]=mat
images={}
for mat in list(a.MATERIALS.values()):
    for node in mat.node_tree.nodes:
        if node.type!='TEX_IMAGE' or not node.image:continue
        old=node.image;file=root/'Textures'/Path(old.filepath).name
        if not file.exists():continue
        if file not in images:
            img=bpy.data.images.load(str(file),check_existing=False)
            img.colorspace_settings.name=old.colorspace_settings.name;img.pack();images[file]=img
        node.image=images[file]
# Open the designer's almond eye slightly while retaining every expression delta.
face=bpy.data.objects['Face'];inv=face.matrix_world.inverted()
for key in face.data.shape_keys.key_blocks:
    for v in key.data:
        p=face.matrix_world@v.co
        if abs(p.x)<.085 and p.y<-.027 and 1.57<p.z<1.638:
            gain=.46*exp(-((abs(p.x)-.04)/.038)**4-((p.z-1.603)/.022)**4)
            p.z+=gain*(p.z-1.603);v.co=inv@p
for v,basis in zip(face.data.vertices,face.data.shape_keys.key_blocks[0].data):v.co=basis.co
from mathutils.bvhtree import BVHTree
skin=BVHTree.FromPolygons([face.matrix_world@v.co for v in face.data.vertices],[list(p.vertices) for p in face.data.polygons if face.material_slots[p.material_index].name=='Spyder_Face'])
def front_y(x,z):
    v,n,i,d=skin.ray_cast(Vector((x,-.26,z)),Vector((0,1,0)),.52)
    return v.y if v is not None else -.104+.055*(abs(x)/.09)**2
for name in ('Chestnut','CopperLocks','DeepLocks','Beard','Whisker'):
    mat=a.material(name,name,.61,0);mat.name='Spyder_'+name
    mat.node_tree.nodes.get('Principled BSDF').inputs['Specular IOR Level'].default_value=.24
def mixed(p):
    x,y,z=p
    if z>.99:return {hips:1.}
    leg='J_Bip_'+('L' if x>0 else 'R')+'_UpperLeg'
    f=min(.68,max(0,(1.01-z)*1.4));return {hips:1-f,leg:f}
# Split back vent and front opening allow the coat to hang independently of each leg.
for side in (-1,1):
    rows=[]
    for j in range(15):
        t=j/14;row=[]
        for i in range(37):
            u=i/36;th=side*(.27+(pi-.29)*u-.065*(1-t)*sin(pi*u))
            folds=(.010*cos(5*th+.7)+.006*cos(9*th))*(1-t)
            z=.525+.548*t+.047*(1-t)*(max(0,1-u*5)+max(0,(u-.82)/.18))
            row.append(((.236-.035*t+folds)*sin(th),-.023-(.173-.013*t+folds)*cos(th),z))
        rows.append(row)
    a.surface('Storm duster • vented skirt',rows,'Shell',mixed,flip=side<0)
    a.tube('Bound skirt opening',[row[0] for row in rows],.003,'Lapel',mixed)
    a.tube('Turned skirt hem',rows[0],.003,'Lapel',mixed)
    # Sew a gusseted handwarmer over each slanted opening. The lip stands
    # proud of the coat so the cuff can meet it while the palm is inside.
    rows=[]
    for j in range(12):
        v=j/11;row=[]
        for k in range(19):
            u=k/18
            width=.102+.106*u
            top=.942+.059*u
            bottom=.787+.018*u+.013*abs(2*u-1)**4
            z=bottom+(top-bottom)*v
            rad=.224+.008*(1-v)
            y=-.029-.174*math.sqrt(max(.05,1-(width/rad)**2))
            y-=.013+.020*sin(pi*u)**.80*sin(pi*v*.83)**.80
            row.append((side*width,y,z))
        rows.append(row)
    def hip_seam(p):
        blend=.14*min(1.,max(0.,(p.z-.88)/.14))
        return {hips:1.-blend,'J_Bip_C_Spine':blend}
    a.surface('Angled duster handwarmer',rows,'Shell',hip_seam,flip=side<0)
    a.tube('Pocket mouth leather binding',rows[-1],.0058,'Binding',hip_seam,n=9)
    for edge in (rows[0],[r[0] for r in rows],[r[-1] for r in rows]):
        a.tube('Handwarmer turned edge',edge,.0026,'Lapel',hip_seam,n=6)
    for j in range(3):
        x=side*(.102+j*.012);a.tube('Probe in breast pocket',[(x,-.159,1.326),(x,-.159,1.389-j*.006)],.0036,'Rivets',ch)
    bx=side*.111
    a.tube('Brass ear tunnel',[(bx+.021*cos(2*pi*i/36),-.008+.007*cos(2*pi*i/36),1.548+.029*sin(2*pi*i/36)) for i in range(37)],.0039,'Bronze',head)
    limb='J_Bip_'+('L' if side>0 else 'R')+'_'
    knee=limb+'LowerLeg';foot=limb+'Foot';forearm=limb+'LowerArm'
    cx=arm.data.bones[foot].head_local.x
    # Curve the boot upper around the ankle. Lacing lands directly on its vamp.
    levels=[(.066,.057,.112,-.020),(.093,.057,.094,-.002),(.129,.055,.079,.019),(.162,.055,.074,.029),(.225,.052,.069,.034),(.268,.053,.070,.034),(.284,.057,.071,.034),(.292,.054,.069,.034)]
    rows=[]
    for z,rx,ry,cy in levels:rows.append([(cx+rx*cos(2*pi*k/36),cy+ry*sin(2*pi*k/36),z) for k in range(36)])
    def boot_weights(p,foot=foot,knee=knee):
        f=min(1,max(0,(p.z-.09)/.079));return {knee:f,foot:1-f}
    a.surface('Laced survey boot',rows,'BootHide',boot_weights,True)
    for idx in range(6):
        z=.133+idx*.022;rx=.054;ry=.075-(z-.133)*.043;cy=.024+min(.010,(z-.13)*.12)
        for sg in (-1,1):
            start=(cx+sg*.030,cy-ry*.847-.004,z);mid=(cx,cy-ry-.004,z+.007);end=(cx-sg*.030,cy-ry*.847-.004,z+.014)
            a.tube('Cross-lacing',[start,mid,end],.0021,'Binding',boot_weights)
    guard=[]
    for z,width in ((.482,.034),(.497,.050),(.570,.054),(.590,.044),(.597,.032)):
        guard.append([(side*.066+width*(k/6-1),-.041-.020*(1-(k/6-1)**2),z) for k in range(13)])
    a.surface('Arched patella guard',guard,'Metal',knee)
    sleeve=[]
    for ax,ry,rz in ((.417,.061,.049),(.44,.059,.049),(.462,.057,.045),(.488,.054,.045),(.520,.048,.042),(.546,.047,.042),(.570,.043,.037),(.584,.042,.036),(.589,.039,.033)):
        sleeve.append([(side*ax,-.010-ry*cos(2*pi*k/36),1.395+rz*sin(2*pi*k/36)) for k in range(36)])
    a.surface('Weathercoat • lower sleeve',sleeve,'Shell',forearm,True)
    a.surface('Leather cuff band',sleeve[-3:],'Binding',forearm,True)
# Seat the roots against the actual forehead. The template's cranium retreats
# at a different rate than an ellipsoid between the hairline and the crown.
def forehead_surface(point,stand):
    x,y,z=point
    if y<-.024 and z>1.628:
        h,_,_,_=skin.ray_cast(Vector((x,-.28,z)),Vector((0,1,0)),.40)
        if h is not None:
            y=min(y,h.y-stand)
    return (x,y,z)
# A shallow, asymmetric widows peak leads into the swept temple hair.
rows=[]
for j in range(16):
    row=[]
    for i in range(80):
        th=2*pi*i/80;front=cos(th)
        end=1.26+.74*(1-front)+max(0.,front)**2*(.16+.038*sin(4*th))+.045*sin(3*th);ang=.012+(end-.012)*j/15
        row.append(forehead_surface((.119*sin(ang)*sin(th),.008-.121*sin(ang)*cos(th),1.625+.151*cos(ang)),.0028))
    rows.append(row)
roots=a.MATERIALS['DeepLocks'].copy()
roots.name='Spyder_RootShadow';a.MATERIALS['RootShadow']=roots
a.surface('Chestnut roots',rows,'RootShadow',head,True)
def lock(name,centres,widths,thick,material,bone=head):
    courses=[];N=len(centres)
    for j,(p,r) in enumerate(zip(centres,widths)):
        p=Vector(p);axis=(Vector(centres[min(N-1,j+1)])-Vector(centres[max(0,j-1)])).normalized()
        radial=Vector((p.x,p.y-.006,0))
        if radial.length<.01:radial=Vector((0,-1.,0))
        out=(radial-axis*axis.dot(radial)).normalized();across=out.cross(axis).normalized()
        courses.append([p+r*(across*cos(2*pi*k/8)+out*thick*sin(2*pi*k/8)) for k in range(8)])
    return a.surface(name,courses,material,bone,True)
def strand(index,angle,layer,front=False):
    length=(.19+.23*(1-cos(angle))*.5+.045*rng.random())*(1.0 if layer==0 else .80)
    phase=rng.uniform(-pi,pi);sweep=(-.34 if angle<.35 else .24);coords=[];width=[]
    for j in range(24):
        t=j/23
        if t<.43:
            u=t/.43;phi=.16+1.14*u;th=angle+sweep*(1-u)+.05*sin(pi*u)
            rr=1+.045*sin(pi*u)+.033*layer
            p=(.121*rr*sin(phi)*sin(th)-.016*(1-u),.009-.125*rr*sin(phi)*cos(th),1.626+.157*rr*cos(phi)+.012*sin(pi*u))
        else:
            u=(t-.43)/.57;th=angle+.11*sin(2.6*pi*u+phase)*sin(pi*u)+.18*u*(1 if angle>0 else -1)
            radius=.120+.020*u+.020*layer+.016*sin(3*pi*u+phase)*sin(pi*u)
            p=(radius*sin(th),.009-radius*cos(th)+.034*u,1.668-length*u)
        coords.append(p);width.append((.019+.005*cos(angle))*((.22+.78*sin(pi*min(.5,t+.07)))*(1-t**2.6))+.00045)
    return lock('Sculpted wave %03d'%index,coords,width,.38,('Chestnut','CopperLocks','Chestnut','DeepLocks')[index%4])
for layer,num in [(0,32),(1,24)]:
    for i in range(num):
        th=.79+i*(2*pi-1.58)/(num-1)+rng.uniform(-.038,.038)
        if th>pi:th-=2*pi
        strand(100*layer+i,th,layer)
# A swept crown and a handful of shorter front waves track the off-centre part.
for i in range(11):
    u=i/10;coord=[];ww=[]
    for j in range(26):
        t=j/25;theta=-.11-.10*u-(.30+1.04*u)*t+.13*sin(pi*t)
        ang=.26+.18*u+(.93+.58*(1-u))*t
        radius=1+.07*sin(pi*t)+.038*cos(2.8*i)
        coord.append((.126*radius*sin(ang)*sin(theta),.001-.130*radius*sin(ang)*cos(theta),1.627+.155*radius*cos(ang)+.023*sin(pi*t)))
        ww.append(.0004+(.010+.005*u)*sin(pi*(.07+.93*t))**.8)
    lock('Side parted forelock',coord,ww,.37,('Chestnut','CopperLocks','DeepLocks')[i%3])
# Sweep fine interleaved locks across the hairline. Tips stop at the brows,
# with the longer outer strands following the temple away from the eye.
for i in range(29):
    u=i/28
    phi0=.55+.17*u
    phi1=1.39+.10*sin(2.4*pi*u)+.14*(1-u)**2+.055*cos(i*1.56)
    angle0=-.31+.23*u
    angle1=-.62+1.84*u
    points=[];widths=[]
    for j in range(32):
        t=j/31;s=t*t*(3-2*t)
        phi=phi0+(phi1-phi0)*t
        theta=angle0+(angle1-angle0)*s-.15*sin(pi*t)
        shell=1.021+.043*sin(pi*t)+.013*sin(1.7*i)
        points.append(forehead_surface((.124*shell*sin(phi)*sin(theta),.003-.126*shell*sin(phi)*cos(theta),1.626+.153*shell*cos(phi)+.008*sin(pi*t)),.0047+.006*sin(pi*t)+.0006*(i%4)))
        widths.append(.00021+(.0061+.0037*(1+cos(i*1.6))*.5)*sin(pi*(.10+.90*t))**.72)
    lock('Swept hairline',points,widths,.37,('Chestnut','DeepLocks','Chestnut','CopperLocks','Chestnut')[i%5])
# Feather the short side from the part past the visible edge of the root mesh.
# Its narrow tips stagger above the brow instead of making a straight band.
for i in range(37):
    u=i/36;theta0=-.22+.45*u;theta1=.24+.99*u
    outer=.025+.013*cos(i*2.39)
    points=[];widths=[]
    for j in range(26):
        t=j/25
        th=theta0+(theta1-theta0)*t**1.27+.10*sin(pi*t)
        ang=.88+t*(.49+.18*u+.055*sin(i*2.09))
        x=.124*(1+outer)*sin(ang)*sin(th)
        y=.004-.129*(1+outer)*sin(ang)*cos(th)
        z=1.625+.154*cos(ang)+.0035*sin(pi*t+i*.72)
        points.append(forehead_surface((x,y,z),.007+.003*sin(pi*t)))
        widths.append(.00018+(.0031+.0017*cos(i*.9)**2)*sin(pi*(.19+.81*t))**.92)
    lock('Temple • feathered root edge',points,widths,.35,('Chestnut','CopperLocks','DeepLocks','Chestnut')[i%4])
def beard_path(h,t):
    start=1.520+.064*abs(h)**1.9
    x=.085*h*(1+.12*sin(pi*t)-.82*t*t)
    y=front_y(.085*h,start)-.0025-.118*t-.040*sin(pi*t)
    z=start-(start-1.324-.039*abs(h)**1.5)*t
    return Vector((x,y,z))
rows=[[beard_path(-1+2*i/58,j/20) for i in range(59)] for j in range(21)]
def beard_bind(p):
    # The tips rest on the front of the coat while the jaw owns the roots.
    t=max(0.,min(1.,(1.505-p.z)/.164));w=.66*t*t*(3-2*t)
    return {head:1-w,ch:w}
a.surface('Contiguous beard foundation',rows,'Beard',beard_bind)
for i in range(135):
    h=-.99+1.98*(i+.4)/135;phase=rng.uniform(0,2*pi);length=rng.uniform(.86,1.11)
    coord=[];ww=[];rad=rng.uniform(.0028,.0064)
    for j in range(23):
        t=j/22;p=beard_path(h,min(1.,t*length))
        if length*t>1:p.z-=(length*t-1)*.19
        p.x+=.0034*sin(11*t+phase)*sin(pi*t)
        p.y-=.0024+.0033*(.5+.5*sin(14*t+phase))*sin(pi*t)
        coord.append(p);ww.append(.00025+rad*sin(pi*(.02+.98*t))**.67)
    lock('Fine curling beard',coord,ww,.34,('Beard','Whisker','Beard','DeepLocks','Beard')[i%5],beard_bind)
for side in (-1,1):
 for k in range(12):
    coord=[];ww=[]
    for i in range(21):
        t=i/20;x=side*(.001+t*(.041+.0016*k));z=1.557+.002*sin(pi*t)-(.017+.0008*k)*t*t+.00055*k
        coord.append((x,front_y(x,z)-.0018-.00025*k,z))
        ww.append(.0003+.0034*sin(pi*(t*.96+.04)))
    lock('Moustache filaments',coord,ww,.43,'Beard' if k%4 else 'Whisker')
# Fine independent hairs soften both the outer silhouette and the roots along the part.
for i in range(82):
    side=-1 if i%2 else 1;ang=side*rng.uniform(.94,2.82);phase=rng.uniform(-pi,pi);end=rng.uniform(1.46,2.65)
    coord=[];ww=[]
    for j in range(22):
        t=j/21;theta=ang+side*.20*t+.08*sin(6*t+phase)*t;phi=.40+end*t
        rx=.123+rng.random()*.0007+.006*sin(pi*t)
        z=1.626+.158*cos(min(1.57,phi))-.108*max(0.,phi-1.57)
        coord.append((rx*sin(min(1.57,phi))*sin(theta),.006-.129*sin(min(1.57,phi))*cos(theta),z+.004*sin(5*t+phase)))
        ww.append(.00016+.00165*sin(pi*(.03+t*.97))**.72)
    lock('Silhouette wisps',coord,ww,.47,'Chestnut' if i%3 else 'CopperLocks')
meta=arm.data.vrm_addon_extension.vrm0.meta;meta.title='Spyder | Reflux City';meta.author='AetherMecha';meta.reference='AetherMecha Spyder turnaround. Humanoid base HairSample_Male (VRoid Project).'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Spyder.blend'),compress=True)

