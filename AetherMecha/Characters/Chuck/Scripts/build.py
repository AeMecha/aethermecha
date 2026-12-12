"""Chuck, patterned on the project's unmodified male VRoid sample."""
import bpy,addon_utils,bmesh,sys,json,math
from pathlib import Path
from mathutils import Vector
from math import sin,cos,pi,exp
root=Path(__file__).resolve().parents[1]
common=root.parent/'Jay/ReferenceEdition'
sys.path.insert(0,str(common/'Scripts'))
import atelier as a
from wardrobe import jacket,ring
bpy.ops.wm.read_factory_settings(use_empty=True)
addon_utils.enable('bl_ext.user_default.vrm',default_set=True)
bpy.ops.import_scene.vrm(filepath=str(common/'Base/HairSample_Male.vrm'))
arm=a.ARM=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE');a.ROOT=root
face,body=bpy.data.objects['Face'],bpy.data.objects['Body']
bpy.data.objects.remove(bpy.data.objects['Hair001'],do_unlink=True)
for n,t,r,m,mask in [('Brows','Brow',.8,0,1),('Mouth','Mouth',.46,0,0),('Iris','Iris',.38,0,1),('Catchlight','EyeLight',.35,0,1),('Sclera','Sclera',.46,0,0),('Face','Face',.64,0,0),('Lashes','Lashes',.8,0,1),('Liner','Liner',.78,0,1),('EyeRim','EyeRim',.74,0,1),('Skin','Body',.7,0,0)]:
 a.material(n,t,r,m,bool(mask))
for k,m in [('Shell',0),('Lapel',0),('Binding',0),('Metal',.67),('Rivets',.67),('Webbing',0),('Shirt',0),('Undershirt',0),('BootHide',.07),('Sole',0),('TrouserWeave',0),('Bronze',.66),('Cyan',.0),('Amber',.0)]:
 a.material(k,k,.36 if k in ('Rivets','Bronze') else .62,m)
for k in ('Cyan','Amber'):
 m=a.MATERIALS[k];bs=m.node_tree.nodes.get('Principled BSDF');tex=next(n for n in m.node_tree.nodes if n.type=='TEX_IMAGE');m.node_tree.links.new(tex.outputs['Color'],bs.inputs['Emission Color']);bs.inputs['Emission Strength'].default_value=2.;a.DESCRIPTORS[k]['em']=k
for i,k in enumerate(['Brows','Mouth','Iris','Catchlight','Sclera','Face','Lashes','Liner','EyeRim']):face.material_slots[i].material=a.MATERIALS[k]
for i,k in [(0,'Skin'),(2,'TrouserWeave'),(3,'BootHide')]:body.material_slots[i].material=a.MATERIALS[k]
bm=bmesh.new();bm.from_mesh(body.data)
def keep(f):
 p=body.matrix_world@f.calc_center_median()
 return f.material_index in (2,3) or f.material_index==0 and (p.z>1.433 and abs(p.x)<.105 or p.z>1.50 or abs(p.x)>.397 and p.z>1.27)
bmesh.ops.delete(bm,geom=[f for f in bm.faces if not keep(f)],context='FACES');bm.to_mesh(body.data);bm.free()
bpy.context.view_layer.objects.active=body;body.select_set(True);bpy.ops.object.material_slot_remove_unused()
jacket()
for o in list(bpy.context.scene.objects):
 if o.name.startswith('Hood') or 'articulated shoulder' in o.name or 'rolled plate' in o.name or 'shoulder rivet' in o.name:bpy.data.objects.remove(o,do_unlink=True)
ch='J_Bip_C_UpperChest';hips='J_Bip_C_Hips'
def surf(name,rows,mat,bone,close=False):return a.surface(name,rows,mat,bone,close)
def box(name,pos,size,mat,bone=ch,b=.002):return a.box(name,pos,size,mat,bone,b)
# High collar with a bias-cut opening below the jaw.
rows=[]
for t in (0,.12,.82,1):
 row=[]
 for i in range(57):
  ang=.72+(2*pi-1.44)*i/56
  row.append(((.086+.009*t)*sin(ang),.001-(.075+.009*t)*cos(ang),1.425+t*(.061-.012*cos(ang))))
 rows.append(row)
surf('Split storm collar',rows,'Lapel',ch);a.tube('Collar binding',rows[-1],.0024,'Binding',ch)
for side in (-1,1):
 pp=[(side*.012,-.118,1.309),(side*.016,-.113,1.353),(side*.050,-.095,1.416),(side*.042,-.079,1.445)]
 a.tube('Folded shirt facing',pp,.004,'Binding',a.torso)
surf('Gray knit undershirt',[[(-w,y,z),(w,y,z)] for w,y,z in [(.006,-.119,1.307),(.020,-.115,1.353),(.04,-.10,1.407),(.046,-.076,1.436)]],'Undershirt',a.torso)
for z,y in [(1.10,-.131),(1.164,-.135),(1.225,-.134),(1.293,-.124)]:a.rivet('Horn shirt button',(0,y-.002,z),.004,'Bronze',a.torso,.48)
a.band('Dark leather belt',1.044,1.074,0,-.014,.153,.122,'Binding',hips);box('Oxidized rectangular buckle',(0,-.139,1.058),(.050,.01,.030),'Bronze',hips)
box('Inset buckle face',(0,-.146,1.058),(.036,.005,.018),'Metal',hips)
# Right pectoral signalling set. Its two lenses share the same rigid mounting point.
box('Receiver case',(-.102,-.124,1.351),(.058,.024,.037),'Metal')
box('Receiver bezel',(-.102,-.139,1.351),(.049,.006,.030),'Bronze')
box('Receiver glass',(-.102,-.144,1.351),(.042,.004,.024),'Binding')
a.tube('Crescent status glyph',[(-.100+.008*cos(t),-.148,1.351+.008*sin(t)) for t in [1.05+i*4.14/21 for i in range(22)]],.0016,'Cyan',ch)
box('Power cell',(-.121,-.113,1.275),(.024,.024,.069),'Metal')
for x in (-.125,-.118):box('Cell light pipe',(x,-.128,1.28),(.0033,.004,.032),'Cyan')
for s in (-1,1):
 box('Collar signal',(s*.073,-.052,1.467),(.004,.003,.009),'Cyan')
 for j in range(2):box('Status stud',(s*.134,-.098,1.318+j*.011),(.008,.004,.004),'Amber')
box('Reinforced upper sleeve',(-.259,-.063,1.405),(.083,.02,.062),'Bronze','J_Bip_R_UpperArm',.009)
box('Recess in sleeve plate',(-.259,-.077,1.405),(.059,.009,.039),'Metal','J_Bip_R_UpperArm',.005)
rows=[[(x,-.008-.039*cos(2*pi*i/40),1.401+.034*sin(2*pi*i/40)) for i in range(40)] for x in (-.585,-.581,-.554,-.552)]
surf('Short wrist covering',rows,'Binding','J_Bip_R_LowerArm',True)
def smooth(a,b,v):
 v=min(1,max(0,(v-a)/(b-a)));return v*v*(3-2*v)
def warp(p):
 x,y,z=p;ax=abs(x)
 if z>1.48 and ax<.145:
  front=smooth(.016,.083,-y);eye=exp(-((ax-.041)/.033)**4-((z-1.605)/.023)**4)*front
  jaw=exp(-((z-1.534)/.062)**2);nose=exp(-(x/.019)**2-((z-1.572)/.026)**2)*front
  return Vector((x*(1.08+.19*jaw+.48*nose)-math.copysign(1,x)*(ax-.041)*.14*eye,y-.019*nose-.010*jaw*front,z-.35*(z-1.603)*eye+.009*jaw+.009*smooth(1.65,1.75,z)))
 neck=exp(-((z-1.47)/.060)**4) if ax<.104 else 0.
 torso=exp(-((z-1.16)/.35)**4);central=1-smooth(.155,.41,ax)
 return Vector((x*(1+central*(.23*torso+.22*neck)+.085*exp(-((z-.85)/.37)**2)),y*(1+central*(.36*torso+.28*neck))-.012*torso*central,z))
sys.path.insert(0,str(root/'Scripts'))
from groom import cut
cut(a,face,body)
for o in [o for o in bpy.context.scene.objects if o.type=='MESH']:
 inv=o.matrix_world.inverted()
 if o==face:
  for k in o.data.shape_keys.key_blocks:
   for v in k.data:v.co=inv@warp(o.matrix_world@v.co)
  for v,b in zip(o.data.vertices,o.data.shape_keys.key_blocks[0].data):v.co=b.co
 else:
  for v in o.data.vertices:v.co=inv@warp(o.matrix_world@v.co)
 for f in o.data.polygons:f.use_smooth=True
for k,m in a.MATERIALS.items():m.name='Chuck_'+k
meta=arm.data.vrm_addon_extension.vrm0.meta;meta.title='Chuck | The Ruby';meta.author='AetherMecha / VRoid Project base';meta.reference='HairSample_Male, VRoid Project (CC0). Character design: AetherMecha.';meta.license_name='Other'
(root/'Textures/Materials.json').write_text(json.dumps(a.DESCRIPTORS,indent=2))
bpy.ops.outliner.orphans_purge(do_recursive=True);bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Chuck.blend'))
