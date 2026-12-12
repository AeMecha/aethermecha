"""Build an independently editable Neoma from Lhaeira's armature and its original VRoid anatomy."""
import bpy,addon_utils,os,math,random,json,numpy as np
from pathlib import Path
from math import sin,cos,pi
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform
ROOT=Path(__file__).resolve().parents[1]
work=Path(os.environ.get('NEOMA_WORK','/tmp/neoma-handoff'))
addon_utils.enable('bl_ext.user_default.vrm',default_set=True)
bpy.ops.wm.open_mainfile(filepath=str(ROOT.parent/'Lhaeira/Lhaeira.blend'))
sc=bpy.context.scene
arm=next(o for o in sc.objects if o.type=='ARMATURE')
arm.hide_set(False)
vr=arm.data.vrm_addon_extension.vrm0
vr.meta.title='Neoma'; vr.meta.version='1.0'; vr.meta.author='AetherMecha'; vr.meta.texture=None
vr.meta.reference='AetherMecha character design. Humanoid base HairSample_Female by pixiv, CC0.'
for ob in list(sc.objects):
 if ob.type=='MESH': bpy.data.objects.remove(ob,do_unlink=True)
for c in list(bpy.data.collections):
 if not c.objects and not c.children: bpy.data.collections.remove(c)
with bpy.data.libraries.load(str(work/'clean-base.blend')) as (data,loaded):
 loaded.objects=['Body','Face']
body,face=loaded.objects
for o in (body,face):
 sc.collection.objects.link(o)
 o.parent=arm
 for m in o.modifiers:
  if m.type=='ARMATURE': m.object=arm
for g in vr.blend_shape_master.blend_shape_groups:
 for b in g.binds: b.mesh.mesh_object_name=face.name
vr.first_person.first_person_bone.bone_name='J_Bip_C_Head'
for o in list(bpy.data.objects):
 if o not in [body,face,arm] and not o.users_collection: bpy.data.objects.remove(o,do_unlink=True)
bpy.context.view_layer.update()
def smooth(x):
 x=np.clip(x,0,1); return x*x*(3-2*x)
def field(p):
 x,y,z=p.T; q=p.copy()
 # One continuous displacement for the insert, scalp border, lips and every facial pose.
 jaw=np.exp(-((z-1.425)/.029)**2)*smooth((-y+.022)/.062)
 q[:,0]+=x*.064*jaw
 q[:,2]+=.0085*smooth((1.445-z)/.053)*smooth((z-1.352)/.035)*smooth((-y+.02)/.068)
 q[:,1]-=.0025*np.exp(-((abs(x)-.049)/.026)**2-((z-1.448)/.023)**2)*smooth((-y-.02)/.05)
 nose=np.exp(-(x/.015)**2-((z-1.449)/.018)**2)*smooth((-y-.069)/.02)
 q[:,1]+=.0028*nose
 lips=np.exp(-(x/.026)**4-((z-1.421)/.01)**2)*smooth((-y-.057)/.022)
 q[:,1]-=.0013*lips
 bust=np.exp(-((abs(x)-.063)/.048)**2-((z-1.204)/.045)**2)*smooth((-y-.05)/.035)
 q[:,1]-=.0105*bust
 q[:,0]+=.002*np.sign(x)*bust
 # The original foot is tilted inside the old pump. Flatten its longitudinal pitch
 # below the ankle, preserving the native toe and ankle bones and upper shin form.
 heel=np.clip((y+.107)/.169,0,1)
 q[:,2]-=(.025+.024*heel)*smooth((.175-z)/.091)
 return q
def deform(o,data):
 mx=np.array(o.matrix_world); inv=np.linalg.inv(mx)
 arr=np.empty(len(data)*3,dtype='f'); data.foreach_get('co',arr)
 a=arr.reshape(-1,3)@mx[:3,:3].T+mx[:3,3]
 q=field(a)@inv[:3,:3].T+inv[:3,3]
 data.foreach_set('co',q.astype('f').ravel())
# Relax the lateral jaw rings across welded positions while preserving eyelid,
# lip and ear topology. The same rest delta is applied to each expression.
base=face.data.shape_keys.key_blocks[0]
rest=np.array([tuple(v.co) for v in base.data])
unique,ix=np.unique(rest.round(6),axis=0,return_inverse=True)
edges=set()
for poly in face.data.polygons:
 if poly.material_index!=7: continue
 for l,r in poly.edge_keys:
  a,b=ix[l],ix[r]
  if a!=b: edges.add((min(a,b),max(a,b)))
src,dst=np.asarray(list(edges)).T
src,dst=np.r_[src,dst],np.r_[dst,src]
tot=np.bincount(src,minlength=len(unique)); coord=unique.copy()
jaw=(tot>0)*smooth((1.461-unique[:,2])/.02)*smooth((abs(unique[:,0])-.013)/.03)*smooth((unique[:,1]-.014)/.030)
# These border coordinates are also owned by the scalp/neck mesh. Pin them
# during smoothing so both sides undergo exactly the same subsequent face field.
body_to_face=face.matrix_world.inverted()@body.matrix_world
from mathutils.kdtree import KDTree
seam_tree=KDTree(len(body.data.vertices))
for v in body.data.vertices: seam_tree.insert(body_to_face@v.co,v.index)
seam_tree.balance()
for i,co in enumerate(unique):
 if jaw[i]>0:
  near=seam_tree.find(Vector(co))[2]
  jaw[i]*=smooth((near-.0002)/.003)
for _ in range(3):
 sums=np.zeros_like(coord); np.add.at(sums,src,coord[dst])
 adj=sums/np.maximum(1,tot[:,None]); coord+=(adj-coord)*jaw[:,None]*.48
delta=(coord-unique)[ix]
for k in face.data.shape_keys.key_blocks:
 vals=np.empty(len(k.data)*3,dtype='f'); k.data.foreach_get('co',vals)
 k.data.foreach_set('co',(vals.reshape(-1,3)+delta).astype('f').ravel())
 deform(face,k.data)
for v,k in zip(face.data.vertices,face.data.shape_keys.key_blocks[0].data): v.co=k.co
deform(body,body.data.vertices)
palette={}; M={}
def material(n,tex=None,col=(1,1,1),rough=.61,metal=0,alpha=False):
 m=bpy.data.materials.new('NM_'+n); m.use_nodes=True
 bs=m.node_tree.nodes['Principled BSDF']; bs.inputs['Base Color'].default_value=(*col,1)
 bs.inputs['Metallic'].default_value=metal; bs.inputs['Roughness'].default_value=rough
 if tex:
  t=m.node_tree.nodes.new('ShaderNodeTexImage')
  t.image=bpy.data.images.load(str(ROOT/'Textures'/(tex+'.png')),check_existing=False)
  t.image.name='NM_Texture_'+tex; t.image.pack(); m.node_tree.links.new(t.outputs['Color'],bs.inputs['Base Color'])
  if alpha: m.node_tree.links.new(t.outputs['Alpha'],bs.inputs['Alpha'])
 palette[n]=dict(texture=tex,color=list(col),rough=rough,metal=metal,alpha=alpha,em=None); M[n]=m
for slot,n in zip(face.material_slots,['Mouth','Sclera','Eyeliner','Lashes','Brows','Iris','EyeLight','Face','EyeExtra']):
 material(n,n,rough=.42 if n in ('Iris','EyeLight','Mouth') else .66,alpha=n!='Face')
 slot.material=M[n]
for n,r in [('Body',.68),('Hair',.52),('Champagne',.52),('Linen',.83),('Crochet',.8)]: material(n,n,rough=r)
body.material_slots[0].material=M['Body']
for n,col,r,m in [('Ivory',(.92,.88,.80),.67,0),('Leather',(.90,.87,.81),.49,0),('Sole',(.53,.35,.22),.77,0),('Clasp',(.58,.39,.17),.32,.69)]:
 material(n,col=col,rough=r,metal=m)
for n in ('Hair','Champagne'):
 M[n].node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.17
exec((ROOT/'Scripts/geometry.py').read_text())
exec((ROOT/'Scripts/hair.py').read_text())
if os.environ.get('NEOMA_STAGE')!='likeness':
 exec((ROOT/'Scripts/dress.py').read_text())
 exec((ROOT/'Scripts/sandals.py').read_text())
(ROOT/'Textures/Materials.json').write_text(json.dumps(palette,indent=2))
for a in bpy.data.screens:
 for area in a.areas:
  if area.type=='VIEW_3D':
   s=area.spaces.active; s.shading.type='MATERIAL'; s.overlay.show_overlays=False
   s.region_3d.view_rotation=Vector((0,1,-.025)).to_track_quat('-Z','Y')
   s.region_3d.view_location=(0,0,.85); s.region_3d.view_distance=2.44
arm.hide_set(True)
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(work/'likeness.blend' if os.environ.get('NEOMA_STAGE')=='likeness' else ROOT/'Neoma.blend'))
