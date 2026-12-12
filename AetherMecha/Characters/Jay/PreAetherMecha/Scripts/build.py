"""Assemble Jay's everyday variant on his actual cinematic face and armature."""
from pathlib import Path
import bpy,bmesh,addon_utils,os,sys,math,json
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from math import sin,cos,pi
root=Path(__file__).resolve().parents[1];ref=root.parent/'ReferenceEdition'
work=Path(os.getenv('JAY_PRE_WORK','/tmp/jay-pre-build'))
sys.path.insert(0,str(root/'Scripts'));sys.dont_write_bytecode=True
import atelier as a
addon_utils.enable('bl_ext.user_default.vrm',default_set=True)
bpy.ops.wm.open_mainfile(filepath=str(ref/'Jay_Reference.blend'))
sc=bpy.context.scene
arm=a.ARM=next(o for o in sc.objects if o.type=='ARMATURE')
face=bpy.data.objects['Face']
# The shorter temple feathers and nape belong to Jay's likeness. Replace only the old parted front and tucked crown.
for o in list(sc.objects):
 if o.type=='MESH' and o!=face and not o.name.startswith(('Temple •','Nape •')):bpy.data.objects.remove(o,do_unlink=True)
with bpy.data.libraries.load(str(work/'source.blend')) as (_,data):
 data.objects=['SourceTailoring','SourceHair']
source,hair=data.objects
for o in (source,hair):
 sc.collection.objects.link(o);o.parent=arm
 for m in o.modifiers:
  if m.type=='ARMATURE':m.object=arm
for o in list(bpy.data.objects):
 if not o.users_collection and o not in (source,hair,arm,face):bpy.data.objects.remove(o,do_unlink=True)
bpy.context.view_layer.update()
def group(name):
 c=bpy.data.collections.new(name);sc.collection.children.link(c);return c
skin_group=group('Jay | face and body'); hair_group=group('Jay | uncovered hair');dress_group=group('Jay | everyday clothes')
def move(o,c):
 if o not in list(c.objects):c.objects.link(o)
 for old in list(o.users_collection):
  if old!=c:old.objects.unlink(o)
def keep_material(o,idx):
 bm=bmesh.new();bm.from_mesh(o.data)
 bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.material_index!=idx],context='FACES')
 bm.to_mesh(o.data);bm.free()
def copy_piece(n,slot):
 o=source.copy();o.data=source.data.copy();sc.collection.objects.link(o)
 o.name=n;keep_material(o,slot);return o
def assign(o,*names):
 o.data.materials.clear()
 for n in names:o.data.materials.append(a.MATERIALS[n])
 for f in o.data.polygons:f.material_index=0
for n,tex,r,cut in [('Brows','Brow',.79,1),('Mouth','Mouth',.48,0),('Iris','Iris',.42,1),('Catchlight','EyeLight',.4,1),('Sclera','Sclera',.47,0),('Face','YoungerFace',.66,0),('Lashes','Lashes',.79,1),('Liner','Liner',.78,1),('EyeRim','EyeRim',.73,1),('Skin','Neck',.68,0),('Hair','Hair',.69,0),('Lock','Lock',.67,0)]:
 a.material(n,tex,r,0,bool(cut))
for n,r in [('Cotton',.89),('CrewRib',.85),('WashedDenim',.83),('IndigoSeam',.84),('Stitch',.81),('Canvas',.79),('Rubber',.73),('Elastic',.89),('Tread',.81)]: a.material(n,n,r)
for slot,n in zip(face.material_slots,['Brows','Mouth','Iris','Catchlight','Sclera','Face','Lashes','Liner','EyeRim']):slot.material=a.MATERIALS[n]
move(face,skin_group)
for o in list(sc.objects):
 if o.name.startswith(('Temple •','Nape •')): assign(o,'Lock');move(o,hair_group)
assign(hair,'Hair');move(hair,hair_group);hair.name='Crown and original weighted layers'
body=copy_piece('Body',0);assign(body,'Skin');move(body,skin_group)
# Repeat precisely the expedition master's head-side seam field on the newly restored intact body.
for v in body.data.vertices:
 p=body.matrix_world@v.co;x,y,z=p
 if z<=1.46:continue
 sx=x+.00051; fr=np.clip((-y-.025)/.049,0,1)
 jaw=np.exp(-((z-1.537)/.034)**2)*fr
 bridge=np.exp(-(sx/.014)**2-((z-1.584)/.031)**2)*fr
 eye=np.exp(-((abs(sx)-.041)/.038)**4-((z-1.606)/.036)**4)*fr
 p.x-=sx*.043*jaw;p.y-=.0042*bridge+.0018*jaw;p.z+=eye*(-.28*(z-1.606)+.0033*(abs(sx)-.03)/.04)
 v.co=body.matrix_world.inverted()@p
pants=copy_piece('Light-wash tapered jeans',2); assign(pants,'WashedDenim');move(pants,dress_group)
def tree(o):
 return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(f.vertices) for f in o.data.polygons])
def barybind(o,tree_,p):
 hit,no,index,dist=tree_.find_nearest(Vector(p));f=o.data.polygons[index]
 from mathutils.geometry import barycentric_transform
 ids=list(f.vertices)[:3]
 w=barycentric_transform(hit,*[o.matrix_world@o.data.vertices[i].co for i in ids],Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1)))
 ws={}
 for vi,value in zip(ids,w):
  for g in o.data.vertices[vi].groups:
   key=o.vertex_groups[g.group].name;ws[key]=ws.get(key,0)+max(0,value)*g.weight
 ordered=sorted(ws.items(),key=lambda x:-x[1])[:4];total=sum(v for k,v in ordered)
 return {k:v/total for k,v in ordered if v>0} if total else {'J_Bip_C_Hips':1}
def smooth(t):
 t=np.clip(t,0,1);return t*t*(3-2*t)
exec((root/'Scripts/outfit.py').read_text())
exec((root/'Scripts/hair.py').read_text())
bpy.data.objects.remove(source,do_unlink=True)
for c in list(bpy.data.collections):
 if not c.objects and not c.children:bpy.data.collections.remove(c)
vr=arm.data.vrm_addon_extension.vrm0
vr.meta.title='Jay | Pre-AetherMecha';vr.meta.texture=None
for g in vr.blend_shape_master.blend_shape_groups:
 for b in g.binds:b.mesh.mesh_object_name=face.name
for im in bpy.data.images:
 if im.packed_file and (root/'Textures'/Path(im.filepath).name).is_file():im.filepath='//Textures/'+Path(im.filepath).name
(root/'Textures/Materials.json').write_text(json.dumps(a.DESCRIPTORS,indent=2))
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.object.select_all(action='DESELECT');arm.select_set(True);bpy.context.view_layer.objects.active=arm
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Jay_Pre_AetherMecha.blend'),relative_remap=False)
