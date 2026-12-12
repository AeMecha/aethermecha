"""Tailor a sealed placket, full sleeves and a structured standing collar on Jay's original bind rig."""
from pathlib import Path
import sys,math,bpy,bmesh
from math import sin,cos,pi
from mathutils import Vector as V
out=Path(__file__).resolve().parents[2]/'Source/EX47E_NightCab'
src=Path('/mnt/MECHA/AetherMecha/Characters/Jay/ReferenceEdition')
sys.path.insert(0,str(src/'Scripts'))
import atelier as sew
from wardrobe import contour
arm=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
sew.ARM=arm
originals=set(bpy.data.objects)
for name,color,rough,metal in [('FlightTwill',(.030,.034,.041),.78,0),('FlightBinding',(.020,.023,.027),.55,.09),('FlightHardware',(.09,.106,.11),.37,.72),('FlightKnit',(.022,.024,.029),.90,0)]:
    m=sew.material(name,rough=rough,metal=metal)
    m.diffuse_color=(*color,1);m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(*color,1)
# Keep the registered hands and boot soles in exactly the same bind locations as the control take.
body=bpy.data.objects['Body'];bm=bmesh.new();bm.from_mesh(body.data)
discard=[p for p in bm.faces if abs((body.matrix_world@p.calc_center_median()).x)<.566]
bmesh.ops.delete(bm,geom=discard,context='FACES');bm.to_mesh(body.data);bm.free()
keep={body,*bpy.data.collections['Boots'].objects,*bpy.data.collections['Gloves'].objects}
for o in bpy.data.collections['Trousers, belt and pouches'].objects:
    if o.name.startswith('Utility trousers') or any(k in o.name for k in ['front slant welt','trouser outer seam']):keep.add(o)
pants=next(o for o in keep if o.name.startswith('Utility trousers'))
for i in range(len(pants.data.materials)):pants.data.materials[i]=sew.MATERIALS['FlightTwill']
def torso(p):return sew.arm_weights(p) if p.z>1.33 and abs(p.x)>.12 else sew.torso(p)
# At the waist, take cross-sections from the actual trousers. The upper suit closes into this waistband.
rows=[contour(z,None,.0022) for z in [1.041,1.057,1.077]]
N=len(rows[0])
def ellipse(rx,ry,cy,z):
    return [V((rx*sin(a),cy-ry*cos(a),z+.0018*sin(2*a))) for a in [i*2*pi/N for i in range(N)]]
for z,rx,ry,cy in [(1.098,.137,.098,-.012),(1.131,.135,.099,-.013),(1.186,.144,.112,-.017),(1.259,.159,.115,-.020),(1.313,.174,.111,-.018),(1.355,.185,.101,-.014),(1.392,.183,.088,-.010),(1.420,.161,.081,-.005),(1.447,.123,.071,0),(1.462,.095,.069,.001)]:
    rows.append(ellipse(rx,ry,cy,z))
sew.surface('Flight coverall torso',rows,'FlightTwill',torso,True,(3.,3.))
# A central covered zip reads as a narrow change of sheen. The harness sits above it.
zipper=[V(r[0])+V((0,-.0018,0)) for r in rows]
sew.tube('Storm placket',zipper,.0052,'FlightBinding',sew.torso,n=8)
sew.tube('Zip welt',[p+V((.0042,-.0021,0)) for p in zipper],.0013,'FlightHardware',sew.torso,n=7)
sew.surface('Flex waist', [contour(z,None,.0042) for z in [1.055,1.058,1.067,1.078]],'FlightBinding',sew.torso,True)
for hand in (-1,1):
    def weight(v):return sew.arm_weights(v)
    levels=[(.105,.061,.048),(.137,.071,.057),(.17,.070,.059),(.202,.065,.057),(.245,.057,.049),(.30,.052,.047),(.338,.049,.044),(.355,.051,.044),(.373,.048,.043),(.393,.046,.042),(.427,.049,.041),(.468,.044,.037),(.517,.039,.033),(.563,.032,.029),(.59,.030,.028),(.607,.029,.027),(.620,.027,.025)]
    rings=[]
    for i,(x,ry,rz) in enumerate(levels):
        cy=-.007+.015*max(0.,(x-.35)/.27)
        points=[]
        for j in range(48):
            t=2*pi*j/48
            fold=.0016*sin(4*t+i*1.1)*(1. if .29<x<.53 else .35)
            points.append(V((hand*(x+.0019*sin(2*t+i*.6)),cy-(ry+fold)*cos(t),1.396+(rz+fold)*sin(t))))
        rings.append(points)
    sew.surface('Flight sleeve '+str(hand),rings,'FlightTwill',weight,True,(2.,3.),flip=hand>0)
    sew.surface('Sealed knit cuff '+str(hand),[[V((p.x, .006+(p.y-.006)*1.035,1.396+(p.z-1.396)*1.035)) for p in row] for row in rings[-3:]],'FlightKnit',weight,True,flip=hand>0)
    sew.tube('Outside sleeve seam '+str(hand),[r[10]+V((0,0,.0014)) for r in rings[2:-2]],.0018,'FlightBinding',weight,n=7)
    breast=[V((hand*x,y,z)) for x,y,z in [(.041,-.124,1.323),(.077,-.118,1.330),(.110,-.105,1.338)]]
    sew.tube('Chest pocket welt '+str(hand),breast,.0034,'FlightBinding',torso,n=8)
# The collar flares away from the respirator, with a lowered split at the throat and raised sides.
chest='J_Bip_C_UpperChest'
import json
pattern=json.loads((out/'FlightCollar_Pattern.json').read_text())
collar=[]
for row in pattern:
    ring=[]
    for i,xyz in enumerate(row):
        point=V(xyz);opposite=V(row[-1-i]);mirrored=V((-opposite.x,opposite.y,opposite.z))
        ring.append(point if point.length_squared>=mirrored.length_squared else mirrored)
    collar.append(ring)
# The knitted gaiter closes the glimpse between the split in the collar and the helmet gasket.
throat=[ellipse(rx,ry,.001,z) for z,rx,ry in [(1.429,.093,.074),(1.460,.083,.069),(1.501,.073,.065)]]
sew.surface('Helmet underseal',throat,'FlightKnit',chest,True)
sew.surface('Stand collar outer',collar,'FlightTwill',chest,False,(2.,1.))
inner=[[V((p.x*.966,.002+(p.y-.002)*.965,p.z-.0014)) for p in row] for row in collar]
sew.surface('Stand collar lining',inner,'FlightKnit',chest,False,flip=True)
sew.surface('Bound collar rim',[collar[-1],inner[-1]],'FlightBinding',chest)
for side in (0,-1):sew.tube('Collar front seam '+str(side),[r[side] for r in collar],.0023,'FlightBinding',chest)
sew.tube('Collar upper piping',collar[-1],.0025,'FlightBinding',chest,n=8)
for o in bpy.data.objects:
    if o not in originals and 'collar' in o.name.lower() and o.type=='MESH':
        group=o.vertex_groups.new(name='Standing collar shell')
        group.add(range(len(o.data.vertices)),1.,'REPLACE')
pieces=keep|{o for o in bpy.data.objects if o not in originals and o.type=='MESH'}
for o in pieces:
    o.hide_set(False);o.hide_viewport=False
    u=o.data.uv_layers
    chosen=next((l for l in u if l.active_render),None) or u.active
    if chosen:
        for l in list(u):
            if l.name!=chosen.name:u.remove(l)
        chosen.name='Surface'
bpy.ops.object.select_all(action='DESELECT')
for o in pieces:o.select_set(True)
bpy.context.view_layer.objects.active=body;bpy.ops.object.join()
body.name='EX47E Pilot';body.data.name='EX47E Pilot';bpy.ops.object.material_slot_remove_unused()
arm.hide_set(False);arm.select_set(True);body.select_set(True)
assert bpy.ops.export_scene.fbx(filepath=str(out/'SK_EX47E_FlightSuit.fbx'),use_selection=True,object_types={'MESH','ARMATURE'},bake_anim=False,add_leaf_bones=False,use_mesh_modifiers=False,mesh_smooth_type='FACE',axis_forward='-Y',axis_up='Z',path_mode='STRIP')=={'FINISHED'}
# A portable Blender source, also used to dress the animated assembly.
for o in list(bpy.context.scene.objects):
    if o not in [arm,body]:bpy.data.objects.remove(o,do_unlink=True)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'EX47E_FlightSuit.blend'),compress=True)
print('FLIGHT SUIT READY',len(body.data.vertices),[m.name for m in body.data.materials])
