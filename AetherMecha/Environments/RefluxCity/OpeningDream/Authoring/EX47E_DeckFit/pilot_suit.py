"""Tailor a flat neckline and turned-up sleeves around the original rigged skin."""
from pathlib import Path
import sys,math,bpy,bmesh
from math import sin,cos,pi
from mathutils import Vector as V
out=Path(__file__).resolve().parents[2]/'Source/EX47E_DeckFit'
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
exec(compile((Path(__file__).parent/'skin.py').read_text(),'skin.py','exec'))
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
neck=[];inner=[]
for i in range(N):
    a=2*pi*i/N;normal=V((sin(a),-cos(a),0))
    hit=skin_at((0,.001,1.465-.008*cos(a)),normal)
    neck.append(hit+normal*.0033);inner.append(hit-normal*.0050)
rows[-1]=[old.lerp(target,.38) for old,target in zip(rows[-2],neck)]
sew.surface('Flight coverall torso',rows,'FlightTwill',torso,True,(3.,3.))
sew.surface('Flat shoulder facing',[rows[-1],neck],'FlightTwill',lambda p: skin_weights(p) if p.z>1.455 else torso(p),True)
sew.surface('Neck edge binding',[neck,inner],'FlightBinding',skin_weights,True)

# A central covered zip reads as a narrow change of sheen. The harness sits above it.
zipper=[V(r[0])+V((0,-.0018,0)) for r in rows]
sew.tube('Storm placket',zipper,.0052,'FlightBinding',sew.torso,n=8)
sew.tube('Zip welt',[p+V((.0042,-.0021,0)) for p in zipper],.0013,'FlightHardware',sew.torso,n=7)
sew.surface('Flex waist', [contour(z,None,.0042) for z in [1.055,1.058,1.067,1.078]],'FlightBinding',sew.torso,True)
for hand in (-1,1):
    def weight(v):return sew.arm_weights(v)
    levels=[(.105,.061,.048),(.137,.071,.057),(.17,.070,.059),(.202,.065,.057),(.245,.057,.049)]
    rings=[]
    for x,ry,rz in levels:
        rings.append([V((hand*x,-.007-ry*cos(t),1.396+rz*sin(t))) for t in [j*2*pi/48 for j in range(48)]])
    def fitted(x,ease,ripple=0.):
        row=[]
        for j in range(48):
            a=j*2*pi/48
            at=x+.0026*sin(a+.4*hand)+.0014*sin(2*a-.7*hand)
            radial=V((0,-cos(a),sin(a)))
            pos=skin_at((hand*at,-.007,1.393),radial)
            row.append(pos+(ease+ripple*sin(3*a+hand))*radial)
        return row
    stop=.350 if hand>0 else .355
    rings.extend([fitted(x,room,.0014) for x,room in [(.271,.012),(.286,.010),(stop-.058,.011),(stop-.055,.009),(stop-.051,.008)]])
    def cuff_weights(p):
        axis=V((p.x,-.007,1.393))
        return skin_weights(skin_at(axis,(p-axis).normalized()))
    def sleeve_weights(p):
        return cuff_weights(p) if abs(p.x)>.251 else weight(p)
    sew.surface('Flight sleeve '+str(hand),rings,'FlightTwill',sleeve_weights,True,(2.,3.),flip=hand>0)
    seam=[r[10]+V((0,0,.0013)) for r in rings[2:-1]]
    sew.tube('Sleeve seam '+str(hand),seam,.0018,'FlightBinding',sleeve_weights,n=7)
    breast=[V((hand*x,y,z)) for x,y,z in [(.041,-.124,1.323),(.077,-.118,1.330),(.110,-.105,1.338)]]
    sew.tube('Chest pocket welt '+str(hand),breast,.0034,'FlightBinding',torso,n=8)
exec(compile((Path(__file__).parent/'roll.py').read_text(),'roll.py','exec'))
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
