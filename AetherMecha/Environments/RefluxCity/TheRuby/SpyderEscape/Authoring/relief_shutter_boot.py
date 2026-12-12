"""Replace the footwear on the shutter resident, preserving the original face keys and rig."""
from pathlib import Path
import bpy,math
from mathutils import Vector
D=Path(__file__).resolve().parents[1]/'Source/Relief'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=str(D/'SK_Evac_Sample3.fbx'))
body=next(o for o in bpy.context.scene.objects if o.type=='MESH')
arm=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
bpy.ops.object.select_all(action='DESELECT')
body.select_set(True)
bpy.context.view_layer.objects.active=body
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='DESELECT')
bpy.ops.object.mode_set(mode='OBJECT')
for v in body.data.vertices:v.select=v.co.z<.365
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.delete(type='VERT')
bpy.ops.object.mode_set(mode='OBJECT')
parts=[]
mats={k:bpy.data.materials.new(k) for k in ('BootLeather','BootSole','BootStitch','BootHardware')}
def piece(n,v,f,m):
 mesh=bpy.data.meshes.new(n);mesh.from_pydata(v,[],f);mesh.update()
 ob=bpy.data.objects.new(n,mesh);bpy.context.collection.objects.link(ob);mesh.materials.append(mats[m]);parts.append(ob)
 soft=ob.vertex_groups.new(name='J_Bip_'+side+'_Foot');shin=ob.vertex_groups.new(name='J_Bip_'+side+'_LowerLeg')
 uv=mesh.uv_layers.new(name=body.data.uv_layers.active.name)
 for i,pt in enumerate(v):
  t=min(1,max(0,(pt[2]-.102)/.083));t=t*t*(3-2*t)
  if t<1:soft.add([i],1-t,'REPLACE')
  if t>0:shin.add([i],t,'REPLACE')
 for poly in mesh.polygons:
  poly.use_smooth=True
  for ix in poly.loop_indices:
   a=mesh.vertices[mesh.loops[ix].vertex_index].co
   uv.data[ix].uv=(9*a.x+3*a.y,5*a.z+5*a.y)
def loft(n,rows,m):
 k=len(rows[0]);v=sum(rows,[]);f=[tuple(reversed(range(k)))]
 for j in range(len(rows)-1):
  for i in range(k):
   a=j*k+i;b=j*k+(i+1)%k;f.append((a,b,b+k,a+k))
 f.append(tuple(range(len(v)-k,len(v))));piece(n,v,f,m)
def rim(z,rx,back,front):
 pts=[]
 for i in range(64):
  a=2*math.pi*i/64;c,s=math.cos(a),math.sin(a)
  heeltoe=(front+back)/2+(front-back)/2*math.copysign(abs(s)**.77,s)
  w=rx*(.88+.12*s+.12*max(0,s)) if z<.114 else rx
  pts.append((sg*(.045+.008*min(1,z/.38))+w*math.copysign(abs(c)**.82,c),heeltoe,z))
 return pts
def tube(n,pts,r,m):
 rows=[]
 for j,q in enumerate(pts):
  t=Vector(pts[min(len(pts)-1,j+1)])-Vector(pts[max(0,j-1)]);t.normalize()
  u=t.cross(Vector((0,1,0)) if abs(t.y)<.88 else Vector((1,0,0))).normalized();v=t.cross(u)
  rows.append([tuple(Vector(q)+r*(math.cos(i*math.tau/8)*u+math.sin(i*math.tau/8)*v)) for i in range(8)])
 loft(n,rows,m)
for side,sg in [('L',-1),('R',1)]:
 cx=sg*.05
 for n,mat,profiles in [('Siped sole','BootSole',[(.003,.042,-.082,.135),(.008,.048,-.087,.143),(.017,.05,-.09,.149),(.029,.049,-.090,.148),(.031,.046,-.087,.144)]),
 ('Stitched welt','BootStitch',[(.029,.049,-.089,.146),(.032,.049,-.089,.146),(.034,.047,-.087,.144)]),
 ('Calf and vamp','BootLeather',[(.031,.047,-.086,.143),(.042,.048,-.085,.141),(.055,.049,-.083,.135),(.068,.049,-.082,.122),(.081,.047,-.079,.102),(.096,.045,-.078,.078),(.111,.043,-.076,.058),(.124,.041,-.075,.044),(.137,.040,-.075,.034),(.150,.041,-.074,.028),(.164,.040,-.074,.025),(.180,.040,-.072,.025),(.203,.040,-.076,.028),(.245,.044,-.082,.029),(.301,.049,-.093,.030),(.354,.054,-.106,.033),(.381,.056,-.108,.035),(.389,.054,-.105,.033)]),
 ('Rolled cuff','BootSole',[(.366,.056,-.108,.035),(.372,.058,-.109,.036),(.383,.058,-.109,.036),(.389,.055,-.107,.035)])]:
  loft(n,[rim(*p) for p in profiles],mat)
  if n=='Calf and vamp':leather=profiles[:]
 def surface(z,a,out=0.):
  lo=next((i for i in range(len(leather)-1) if z<=leather[i+1][0]),len(leather)-2)
  p,q=leather[lo:lo+2];t=max(0.,min(1.,(z-p[0])/(q[0]-p[0])))
  rx,back,front=[p[i]+t*(q[i]-p[i]) for i in (1,2,3)];c,s=math.cos(a),math.sin(a)
  width=rx*(.88+.12*s+.12*max(0,s)) if z<.114 else rx
  return (sg*(.045+.008*min(1,z/.38))+(width+out)*math.copysign(abs(c)**.82,c),(front+back)/2+((front-back)/2+out)*math.copysign(abs(s)**.77,s),z)
 def panel(name,m,verts):
  k=len(verts[0]);piece(name,sum(verts,[]),[(j*k+i,j*k+i+1,(j+1)*k+i+1,(j+1)*k+i) for j in range(len(verts)-1) for i in range(k-1)],m)
 for center,spread,depth in [(.172,.010,.0037),(.324,.012,.0042)]:
  loft('Gaiter strap',[ [surface(center+h+.005*math.sin(a),a,depth-.001*(abs(h)>.007)) for a in [math.tau*k/64 for k in range(64)]] for h in [-spread,-spread+.002,spread-.002,spread]],'BootSole')
  angle=.07 if sg>0 else math.pi-.07
  ps=[surface(center+h+.005*math.sin(a),a,depth+.0024) for h,a in [(-spread,angle-.31),(-spread,angle+.31),(spread,angle+.31),(spread,angle-.31),(-spread,angle-.31)]]
  tube('Gunmetal buckle',ps,.0028,'BootHardware')
  tube('Buckle tongue',[surface(center,a,depth+.0036) for a in [angle-.28,angle+.20]],.0019,'BootHardware')
 for s in (-1,1):
  mid=math.pi*.5+s*1.16
  pts=lambda a,t:surface(.033+t*(.315+.025*math.cos(a-mid)-.06*abs(math.sin(a-mid))),a,.0017)
  angles=[mid-.59+1.18*k/16 for k in range(17)]
  panel('Gaiter side quarter','BootLeather',[[pts(a,t/12) for a in angles] for t in range(13)])
  for a in (angles[0],angles[-1]):
   for k in range(16):
    t=k/16;t2=(k+.55)/16
    tube('Quarter lockstitch',[pts(a,t),pts(a,t2)],.0008,'BootStitch')
 panel('Toe scuff guard','BootSole',[[surface(.034+t*(.029+.014*math.sin(a)**2),a,.0026) for a in [.02+math.pi*k/32 for k in range(33)]] for t in [0,.16,.66,1.]])
 panel('Gusseted tongue','BootLeather',[[surface(z,math.pi/2-.54+1.08*k/20,.0032+.0009*math.cos(k/20*math.pi*2)) for k in range(21)] for z in [.08,.09,.103,.12,.134,.15,.165,.182,.205,.232,.264,.305,.348,.37]])
 for j in range(6):
  z=[.105,.126,.15,.184,.223,.265][j];y=[.066,.046,.034,.029,.030,.031][j];ny=[.046,.034,.029,.030,.031,.032][j];nz=[.126,.15,.184,.223,.265,.305][j]
  for s in (-1,1):
   tube('Cross lace',[surface(z+(nz-z)*k/8,math.pi*.5+s*.64*(1.-k/4),.0050+.0012*math.sin(math.pi*k/8)) for k in range(9)],.0018,'BootSole')
   tube('Eyelet',[surface(z+.0033*math.sin(k*math.tau/12),math.pi*.5+s*.64+.075*math.cos(k*math.tau/12),.0042) for k in range(13)],.0012,'BootHardware')
 for s in (-1,1):
  tube('Quarter seam',[(cx+s*.039,-.055,.055),(cx+s*.042,-.055,.10),(cx+s*.035,-.047,.17),(cx+s*.044,-.065,.29),(cx+s*.050,-.075,.373)],.00125,'BootStitch')
 tube('Heel loop',[(cx-.008,-.102,.353),(cx-.006,-.118,.395),(cx+.006,-.118,.396),(cx+.008,-.102,.353)],.0041,'BootLeather')
bpy.ops.object.select_all(action='DESELECT')
for ob in [body,*parts]:ob.select_set(True)
bpy.context.view_layer.objects.active=body;bpy.ops.object.join()
arm.select_set(True);body.select_set(True)
bpy.ops.export_scene.fbx(filepath=str(D/'SK_ShutterResident.fbx'),use_selection=True,object_types={'MESH','ARMATURE'},bake_anim=False,add_leaf_bones=False,use_mesh_modifiers=False,mesh_smooth_type='FACE',axis_forward='-Y',axis_up='Z',path_mode='STRIP')
print('SHUTTER FOOTWEAR',len(body.data.vertices),len(body.data.shape_keys.key_blocks))
