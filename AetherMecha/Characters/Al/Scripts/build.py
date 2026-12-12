"""Al, the maintenance chief at The Ruby."""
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
for k,rough in [('Coverall',.86),('CoverallTrim',.87),('Acetate',.39),('Stubble',.84),('ServicePatch',.91),('ClubShell',.74),('ShellWelt',.88),('RubyMark',.90)]:
 a.material(k,k,rough);a.DESCRIPTORS[k]['spec']=.29 if k=='Acetate' else .20
for i,k in enumerate(['Brows','Mouth','Iris','Catchlight','Sclera','Face','Lashes','Liner','EyeRim']):face.material_slots[i].material=a.MATERIALS[k]
for i,k in [(0,'Skin'),(2,'TrouserWeave'),(3,'BootHide')]:body.material_slots[i].material=a.MATERIALS[k]
bm=bmesh.new();bm.from_mesh(body.data)
def keep(f):
 p=body.matrix_world@f.calc_center_median()
 return f.material_index in (2,3) or f.material_index==0 and (p.z>1.442 and abs(p.x)<.068 or p.z>1.50 or abs(p.x)>.436 and p.z>1.27)
bmesh.ops.delete(bm,geom=[f for f in bm.faces if not keep(f)],context='FACES');bm.to_mesh(body.data);bm.free()
bpy.context.view_layer.objects.active=body;body.select_set(True);bpy.ops.object.material_slot_remove_unused()
sys.path.insert(0,str(root/'Scripts'))
from workwear import make
make(a,ring)
from ruby_shell import dress
dress(a)
def smooth(a,b,v):
 v=min(1,max(0,(v-a)/(b-a)));return v*v*(3-2*v)
def warp(p):
 x,y,z=p;ax=abs(x)
 if z>1.48 and ax<.145:
  front=smooth(.016,.083,-y);eye=exp(-((ax-.041)/.033)**4-((z-1.605)/.023)**4)*front
  jaw=exp(-((z-1.534)/.062)**2);nose=exp(-(x/.019)**2-((z-1.572)/.026)**2)*front
  return Vector((x*(1.08+.175*jaw+.32*nose)-math.copysign(1,x)*.009*smooth(.077,.103,ax)-math.copysign(1,x)*(ax-.041)*.12*eye,y-.014*nose-.0075*jaw*front,z-.29*(z-1.603)*eye+.006*jaw))
 neck=exp(-((z-1.47)/.066)**4) if ax<.113 else 0.
 torso=exp(-((z-1.15)/.35)**4);central=1-smooth(.16,.44,ax)
 abdomen=exp(-((z-1.09)/.17)**2)
 return Vector((x*(1+central*(.23*torso-.135*abdomen+.29*neck)+.12*exp(-((z-.85)/.35)**2)),y*(1+central*(.31*torso+.30*neck-.095*abdomen))-(.013-.006*abdomen)*torso*central,z))
sys.path.insert(0,str(root/'Scripts'))
# The original head remains bare. Stubble lives in its diffuse map.
# Re-use the existing head surface. A dedicated cylindrical follicle UV preserves
# print detail even where the original scalp shares a small face-atlas swatch.
for ob,skin in ((face,a.MATERIALS['Face']),(body,a.MATERIALS['Skin'])):
 me=ob.data;me.materials.append(a.MATERIALS['Stubble']);new=len(me.materials)-1
 for f in me.polygons:
  if me.materials[f.material_index]!=skin:continue
  mid=ob.matrix_world@f.center
  theta=math.atan2(mid.x,-mid.y-.006);side=min(1,abs(theta)/2.5)
  if mid.z < 1.630-.073*side or (abs(mid.x)>.080 and mid.y>-.030 and mid.z<1.642):continue
  f.material_index=new;vals=[]
  for li in f.loop_indices:
   v=ob.matrix_world@me.vertices[me.loops[li].vertex_index].co
   vals.append([(math.atan2(v.x,-v.y-.006)+pi)/(2*pi),(v.z-1.50)/.30])
  if max(q[0] for q in vals)-min(q[0] for q in vals)>.5:
   for q in vals:
    if q[0]<.5:q[0]+=1
  for li,q in zip(f.loop_indices,vals):me.uv_layers.active.data[li].uv=q
for o in [o for o in bpy.context.scene.objects if o.type=='MESH']:
 inv=o.matrix_world.inverted()
 if o==face:
  for k in o.data.shape_keys.key_blocks:
   for v in k.data:v.co=inv@warp(o.matrix_world@v.co)
  for v,b in zip(o.data.vertices,o.data.shape_keys.key_blocks[0].data):v.co=b.co
 else:
  for v in o.data.vertices:v.co=inv@warp(o.matrix_world@v.co)
 for f in o.data.polygons:f.use_smooth=True
# Build the eyewear in final head coordinates. Every optical part follows one rigid
# head bone. Forward clearance is computed from the shaped facial surface.
from mathutils.bvhtree import BVHTree
face.data.calc_loop_triangles()
coords=[face.matrix_world@v.co for v in face.data.shape_keys.key_blocks[0].data]
tri=[tuple(t.vertices) for t in face.data.loop_triangles if t.material_index==5]
tree=BVHTree.FromPolygons(coords,tri,all_triangles=True)
def skin_y(x,z):
 hit=tree.ray_cast(Vector((x,-.42,z)),Vector((0,1,0)),.63)[0]
 return hit.y if hit is not None else -.08
head='J_Bip_C_Head'
def cut_strip(name,path,width,depth,bevel,depth_axis,closed=False):
 # A flat stock section with four broken edges. The wide faces catch the lamp
 # separately from the slender chamfers, even during a head turn.
 path=[Vector(p) for p in path];rows=[]
 for i,p in enumerate(path):
  before=path[(i-1)%len(path)] if closed or i else p
  after=path[(i+1)%len(path)] if closed or i<len(path)-1 else p
  along=(after-before).normalized()
  ref=Vector(depth_axis)
  thin=(ref-along*ref.dot(along)).normalized()
  wide=thin.cross(along)
  w=(width(p) if callable(width) else width)*.5;d=depth*.5
  section=[(w-bevel,-d),(w,-d+bevel),(w,d-bevel),(w-bevel,d),
           (-w+bevel,d),(-w,d-bevel),(-w,-d+bevel),(-w+bevel,-d)]
  rows.append([p+wide*x+thin*y for x,y in section])
 verts=[tuple(p) for row in rows for p in row];faces=[];uv=[]
 for i in range(len(path) if closed else len(path)-1):
  nxt=(i+1)%len(path)
  for j in range(8):
   k=(j+1)%8;faces.append((8*i+j,8*i+k,8*nxt+k,8*nxt+j));uv.append([(0,0),(1,0),(1,1),(0,1)])
 if not closed:
  faces.extend([tuple(reversed(range(8))),tuple(range(len(verts)-8,len(verts)))])
  uv.extend([[(.5+.45*cos(k*pi/4),.5+.45*sin(k*pi/4)) for k in range(8)]]*2)
 return a.mesh(name,verts,faces,uv,'Acetate',head,smooth=False)
for side in (-1,1):
 row=[]
 for k in range(112):
  t=2*pi*k/112;ct=cos(t);st=sin(t)
  x=.042+.0365*math.copysign(abs(ct)**.61,ct)
  z=1.606+.0166*math.copysign(abs(st)**.65,st)+.0015*ct
  row.append((side*x,min(-.123+.019*(x/.08)**2,skin_y(side*x,z)-.0049),z))
 cut_strip('Satin black / bevelled eyewire',row,lambda p:.0022+.0009*smooth(1.593,1.620,p.z),.0022,.00038,(0,1,0),True)
 rim=Vector(row[0])
 pts=[rim,Vector((side*.083,rim.y+.001,rim.z)),Vector((side*.0865,rim.y+.004,rim.z))]
 for x,y,z in [(.091,-.094,1.608),(.096,-.083,1.609),(.100,-.063,1.611),(.104,-.039,1.613),(.105,-.017,1.613),(.103,.000,1.610),(.098,.010,1.604),(.091,.019,1.596)]:
  pts.append(Vector((side*x,y,z)))
 # Use vertical thickness axis for the temple so its outside reads as flat.
 cut_strip('Satin black / slim temple',pts,.0019,.0031,.00035,(0,0,1))
bridge=[]
for j in range(19):
 x=-.0065+.013*j/18;z=1.605+.0023*(1-(x/.0065)**2)
 bridge.append((x,min(-.123,skin_y(x,z)-.0049),z))
cut_strip('Satin black / pressed bridge',bridge,.0022,.0021,.00034,(0,1,0))
for name in ('Sclera','Iris','Catchlight','EyeRim','Liner','Lashes','Face','Skin','Stubble'):
 a.DESCRIPTORS[name]['spec']=.14 if name in ('Skin','Stubble','Face') else .055
 if name in ('Iris','Sclera'):a.DESCRIPTORS[name]['rough']=.70
 bs=a.MATERIALS[name].node_tree.nodes.get('Principled BSDF');bs.inputs['Specular IOR Level'].default_value=a.DESCRIPTORS[name]['spec'];bs.inputs['Roughness'].default_value=a.DESCRIPTORS[name]['rough']
for k,m in a.MATERIALS.items():m.name='Al_'+k
meta=arm.data.vrm_addon_extension.vrm0.meta;meta.title='Al | The Ruby';meta.author='AetherMecha / VRoid Project base';meta.reference='HairSample_Male, VRoid Project (CC0). Character design: AetherMecha.';meta.license_name='Other'
(root/'Textures/Materials.json').write_text(json.dumps(a.DESCRIPTORS,indent=2))
bpy.ops.outliner.orphans_purge(do_recursive=True);bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Al.blend'))
