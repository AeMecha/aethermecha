"""Build Ryder on the project's expressive male VRoid skeleton. Bind coordinates are metres."""
from pathlib import Path
import bpy, sys, json, math
from math import cos,sin,pi
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import numpy as np
r=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(r.parent/'Chuck/Chuck.blend'))
sys.path[:0]=[str(r.parent/'Jay/ReferenceEdition/Scripts'),str(r.parent/'Chuck/Scripts')]
import atelier as a, groom
arm=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE');a.ARM=arm;a.ROOT=r
for o in list(bpy.context.scene.objects):
    if o.type=='MESH' and any(k in o.name.lower() for k in ('norwood','clipped gray','receiver','crescent status','power cell','cell light','collar signal','status stud','reinforced upper sleeve','recess in sleeve','short wrist covering')):
        bpy.data.objects.remove(o,do_unlink=True)
images={}
for m in bpy.data.materials:
    if not m.name.startswith('Chuck_'):continue
    k=m.name[6:];m.name='Ryder_'+k;a.MATERIALS[k]=m
    for node in m.node_tree.nodes:
        if node.type!='TEX_IMAGE' or not node.image:continue
        old=node.image;file=r/'Textures'/Path(old.filepath).name
        if not file.exists():continue
        if file not in images:
            im=bpy.data.images.load(str(file),check_existing=False);im.colorspace_settings.name=old.colorspace_settings.name;im.pack();images[file]=im
        node.image=images[file]
for k in ('Frame','Tool','Lens','Enamel','Insignia','Fade'):
    m=a.material(k,k);m.name='Ryder_'+k
    spec=json.loads((r/'Textures/Materials.json').read_text())[k];bs=m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Roughness'].default_value=spec['rough'];bs.inputs['Metallic'].default_value=spec['metal']
    bs.inputs['Alpha'].default_value=spec.get('opacity',1.)
head='J_Bip_C_Head';hips='J_Bip_C_Hips';ch='J_Bip_C_UpperChest';face=bpy.data.objects['Face'];body=bpy.data.objects['Body']
groom.temple_height=lambda t:float(np.interp(abs(t),[0,.3,.68,1.,1.22,1.40,1.63,1.92,2.28,pi],[1.675,1.680,1.674,1.652,1.603,1.631,1.643,1.625,1.59,1.573]))
sys.path.insert(0,str(r/'Authoring'))
from crop import cut
cut(a,[groom.skin_triangles(face,a.MATERIALS['Face']),groom.skin_triangles(body,a.MATERIALS['Skin'])])
def tree_for(obs):
    pts=[];faces=[]
    for ob in obs:
        n=len(pts);pts.extend([ob.matrix_world@v.co for v in ob.data.vertices]);faces.extend([[n+i for i in p.vertices] for p in ob.data.polygons])
    return BVHTree.FromPolygons(pts,faces)
skin=tree_for([face,body])
def front(x,z):
    p=skin.ray_cast(Vector((x,-.4,z)),Vector((0,1,0)),.6)[0]
    return p.y if p else -.064
def plane_y(x):
    return -.124+.041*(abs(x)/.090)**1.55
# Slightly swept trapezoids, a machined bridge and temples ending behind each ear.
for side in [-1,1]:
    corners=[(.009,1.625),(.034,1.628),(.091,1.625),(.103,1.616),(.097,1.591),(.082,1.583),(.028,1.585),(.015,1.593)]
    corners=[(.845*x,1.608+.685*(z-1.608)) for x,z in corners]
    line=[]
    for j,pt in enumerate(corners):
        prev=np.asarray(corners[j-1]);here=np.asarray(pt);after=np.asarray(corners[(j+1)%len(corners)])
        p=here*.84+prev*.16;q=here*.84+after*.16
        for t in (0,.33,.67,1):
            x,z=(1-t)**2*p+2*t*(1-t)*here+t*t*q;x*=side
            line.append((x,plane_y(x),z))
    center=Vector((side*.047,plane_y(.047)-.0021,1.607))
    a.surface('Smoke amber optical lens',[[center+(Vector(p)-center)*k for p in line] for k in (.002,.30,.65,.98)],'Lens',head,True)
    a.tube('Graphite lens rim',line,.00225,'Frame',head,9,True)
    a.tube('Brow rail',[(side*x,plane_y(x)-.0016,z) for x,z in [(.013,1.621),(.043,1.623),(.072,1.621),(.085,1.618)]],.00265,'Frame',head,10)
    a.tube('Rubberized folding temple',[(side*x,y,z) for x,y,z in [(.085,plane_y(.085),1.614),(.090,-.073,1.616),(.096,-.054,1.620),(.100,-.034,1.624),(.106,-.008,1.627),(.116,.014,1.625),(.112,.035,1.615),(.104,.044,1.607)]],.0031,'Frame',head,10)
    a.box('Hinge casing',(side*.092,-.068,1.617),(.008,.019,.009),'Frame',head,.002)
    a.box('Copper hinge key',(side*.0965,-.069,1.618),(.0015,.007,.0037),'Enamel',head,.0007)
a.tube('Saddle bridge',[(-.014,plane_y(.014),1.616),(-.007,-.1207,1.619),(0,-.1195,1.620),(.007,-.1207,1.619),(.014,plane_y(.014),1.616)],.00235,'Frame',head,10)
shell=tree_for([o for o in bpy.context.scene.objects if o.type=='MESH' and any(k in o.name.lower() for k in ['open field shell','chest patch','pocket flap','notched lapel','gathered sleeve'])])
def surface_y(x,z,back=False):
    y=.4 if back else -.4;sign=1 if back else -1
    p=shell.ray_cast(Vector((x,y,z)),Vector((0,-sign,0)),.8)[0]
    return p.y+sign*.0024 if p else sign*.102
for s in [-1,1]:
    for back in [False,True]:
        rows=[]
        for j in range(3):
            line=[]
            for i in range(25):
                t=i/24;x=s*(.061+.175*t);z=1.376+.025*t-.026*t*t+.014*j/2
                line.append((x,surface_y(x,z,back),z))
            rows.append(line)
        a.surface('Ember service yoke',rows,'Enamel',a.arm_weights,flip=back)
    for x0,z0 in [(.102,1.287)] if s==1 else []:
        a.surface('Crossed spanners chest patch',[[(s*x,surface_y(s*x,z)-.003,z) for x in np.linspace(x0-.027,x0+.027,9)] for z in np.linspace(z0-.027,z0+.027,9)],'Insignia',a.torso)
    lower='J_Bip_'+('L' if s>0 else 'R')+'_LowerLeg'
    knee=arm.data.bones[lower].head_local
    a.box('Articulated knee guard',(knee.x,knee.y-.047,knee.z-.027),(.087,.030,.106),'Tool',lower,.014)
    for z in [knee.z+.006,knee.z-.065]:
        a.box('Kneepad keeper',(knee.x,knee.y-.063,z),(.067,.004,.006),'Frame',lower,.002)
# Large shop emblem follows the curve of the back.
a.surface('Mechanics guild back badge',[[(x,surface_y(x,z,True)+.002,z) for x in np.linspace(-.081,.081,15)] for z in np.linspace(1.159,1.321,14)],'Insignia',a.torso,flip=True)
a.box('Belt tool roll',(-.190,-.045,1.005),(.057,.090,.105),'Binding',hips,.009)
for i in range(3):
    x=-.207;y=-.073+.023*i
    a.tube('Pocket driver shank',[(x,y,.998),(x,y,1.087+i*.004)],.0038,'Tool',hips,8)
    a.tube('Pocket driver handle',[(x,y,1.052),(x,y,1.091+i*.004)],.0073,'Enamel' if i!=1 else 'Frame',hips,10)
meta=arm.data.vrm_addon_extension.vrm0.meta
meta.title='Ryder | Reflux City mech mechanic';meta.author='AetherMecha / VRoid Project base';meta.reference='HairSample_Male, VRoid Project (CC0). Ryder design reference supplied by AetherMecha.';meta.texture=None
for o in bpy.context.scene.objects:
    if o.type=='MESH':
        for p in o.data.polygons:p.use_smooth=True
bpy.ops.outliner.orphans_purge(do_recursive=True);bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(r/'Ryder.blend'))
