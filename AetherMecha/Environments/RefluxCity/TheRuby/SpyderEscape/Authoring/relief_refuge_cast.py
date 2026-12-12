"""Two skinned hero costumes, preserving the original VRoid rig, facial shapes and finger weights."""
from pathlib import Path
import bpy,numpy as np,math,sys
here=Path(__file__).resolve().parent;sys.path.insert(0,str(here))
from relief_refuge_vrm import Model,xyz
D=here.parent/'Source/Relief'
expressions=('ALL_Surprised','EYE_Surprised','BRW_Sorrow','MTH_A','MTH_Down','EYE_Close','BRW_Angry')
def smooth(x):v=np.clip(x,0,1);return v*v*(3-2*v)
for who,name in [('Sample2','Wren'),('Sample3','Sera')]:
 adult=name=='Sera';bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.fbx(filepath=str(D/('SK_ShutterResident.fbx' if adult else 'SK_Evac_Sample2.fbx')),use_anim=False)
 arm=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE');old=[o for o in bpy.context.scene.objects if o.type=='MESH']
 m=Model(who)
 from mathutils.kdtree import KDTree
 # Transfer sleeve weights after tailoring, using the skin under its new position.
 under=[];influences=[]
 for skin_mesh in m.g['meshes']:
  node=next(n for n in m.g['nodes'] if n.get('mesh')==m.g['meshes'].index(skin_mesh));jn=[m.g['nodes'][k]['name'] for k in m.g['skins'][node['skin']]['joints']]
  for pr in skin_mesh['primitives']:
   if pr['material']!=9:continue
   at=pr['attributes'];ids=np.unique(m.acc(pr['indices']));pv=xyz(m.acc(at['POSITION'])[ids]);js=m.acc(at['JOINTS_0'])[ids];ws=m.acc(at['WEIGHTS_0'])[ids]
   for point,jj,ww in zip(pv,js,ws):
    if abs(point[0])<.18 or point[2]<(1.18 if adult else .94):continue
    under.append(point);influences.append([(jn[j],float(v)) for j,v in zip(jj,ww) if v>.0001 and jn[j] in arm.data.bones])
 tree=KDTree(len(under))
 for j,p in enumerate(under):tree.insert(p,j)
 tree.balance()
 arm_body=None
 verts=[];polys=[];uvs=[];mids=[];weights=[];morph={n:[] for n in expressions}
 def add(p,uv,wt,delta=None):
  k=len(verts);verts.extend(p);uvs.extend(uv);weights.extend(wt)
  for n in expressions:morph[n].append((k,delta[n])) if delta and n in delta else None
  return k
 for idx,base in enumerate(m.g['meshes']):
  node=next(n for n in m.g['nodes'] if n.get('mesh')==idx)
  names=[m.g['nodes'][j]['name'] for j in m.g['skins'][node['skin']]['joints']]
  for pr in base['primitives']:
   mi=pr['material']
   if adult and mi==11:continue
   at=pr['attributes'];faces=m.acc(pr['indices']).reshape(-1,3);ids,inv=np.unique(faces,return_inverse=True)
   pts=xyz(m.acc(at['POSITION'])[ids]);uv=m.acc(at['TEXCOORD_0'])[ids].copy();uv[:,1]=1-uv[:,1]
   js=m.acc(at['JOINTS_0'])[ids];ws=m.acc(at['WEIGHTS_0'])[ids]
   wts=[[(names[j],float(w)) for j,w in zip(jj,ww) if w>.0001 and names[j] in arm.data.bones] for jj,ww in zip(js,ws)]
   for i,wt in enumerate(wts):
    if not wt:wts[i]=[('J_Bip_C_Head' if mi>=12 or idx==0 else 'J_Bip_C_Hips',1.)]
   if mi==9 and pts[:,2].min()<.30 and np.abs(pts[:,0]).max()>.40:
    assert arm_body is None
    arm_body=(pts.copy(),inv.reshape(-1,3),wts)
   if mi==10:
    # Maintain ease over the deltoid and elbow. Both layers inherit the same
    # limb twist; an isolated clothing bone must not pull a seam off the skin.
    ax=np.abs(pts[:,0]);arm_band=smooth((ax-.125)/.075)
    shoulder_z=1.334 if adult else 1.085
    radial=pts[:,1:3]-np.array([.014,shoulder_z]);radial/=np.maximum(np.linalg.norm(radial,axis=1)[:,None],.001)
    pts[:,1:3]+=((.0045+.0025*np.sin(52*ax))*arm_band*smooth((.13-np.abs(pts[:,2]-shoulder_z))/.045))[:,None]*radial
    hem=smooth(((1.05 if adult else .90)-pts[:,2])/.32)*(1-arm_band)
    fold=np.sin(12*np.arctan2(pts[:,1],pts[:,0]+.0001)+8*pts[:,2])*.004*hem
    pts[:,:2]+=pts[:,:2]/np.maximum(np.linalg.norm(pts[:,:2],axis=1)[:,None],.001)*fold[:,None]
    shoulder=1.317 if adult else 1.074;elbow=.30 if adult else .235
    for vi,p in enumerate(pts):
     u0=abs(p[0])
     if '--standalone-hands' in sys.argv or u0<=elbow or abs(p[2]-shoulder)>.12:continue
     ratio=smooth((u0-elbow)/.075);new_x=elbow+(u0-elbow)*(.46 if adult else .50)
     p[0]=np.sign(p[0])*new_x;p[1]=.005+(p[1]-.005)*(1-.37*ratio);p[2]=shoulder+(p[2]-shoulder)*(1-.34*ratio)
     close=tree.find_n(p,4);ww={}
     for _,k,dist in close:
      for joint,value in influences[k]:ww[joint]=ww.get(joint,0.)+value/max(.00003,dist**2)
     top=sorted(ww.items(),key=lambda v:-v[1])[:4];total=sum(v for _,v in top)
     if total:wts[vi]=[(joint,v/total) for joint,v in top]
   delta={}
   for j,ex in enumerate(pr.get('extras',{}).get('targetNames',[])):
    short=next((n for n in expressions if ex.endswith(n)),None)
    if short:delta[short]=xyz(m.acc(pr['targets'][j]['POSITION'])[ids])
   k=add(pts,uv,wts,delta)
   for fc in inv.reshape(-1,3):
    x,y,z=pts[fc].mean(0)
    if adult and mi==9 and z<.35:continue
    slot=mi
    if adult and mi==9 and .34<z<1.421 and abs(x)<.498:slot=16
    if mi==9 and abs(x)>(.31 if adult else .24) and abs(z-(1.32 if adult else 1.075))<.14:slot=22
    if mi==9 and abs(x)>(.135 if adult else .11) and abs(z-(1.335 if adult else 1.08))<.135:
     # The cap sleeve sits over a fitted knit layer. Cut a continuous cuff
     # through the arm topology so the exposed skin starts on a finished edge.
     edge=.423 if adult else .348;hem_width=.009 if adult else .007
     band=[(k+j,abs(pts[j,0])) for j in fc]
     def clip_band(rows,limit,low):
      output=[]
      for (v0,x0),(v1,x1) in zip(rows,rows[1:]+rows[:1]):
       inside0=(x0<=limit) if low else (x0>=limit);inside1=(x1<=limit) if low else (x1>=limit)
       if inside0:output.append((v0,x0))
       if inside0!=inside1:
        t=(limit-x0)/(x1-x0);point=np.asarray(verts[v0])*(1-t)+np.asarray(verts[v1])*t
        tex=np.asarray(uvs[v0])*(1-t)+np.asarray(uvs[v1])*t;values={}
        for vi,fac in ((v0,1-t),(v1,t)):
         for joint,wt in weights[vi]:values[joint]=values.get(joint,0.)+fac*wt
        ix=add([point],[tex],[sorted(values.items(),key=lambda v:-v[1])[:4]]);output.append((ix,limit))
      return output
     for rows,material in [(clip_band(band,edge-hem_width,True),23),(clip_band(clip_band(band,edge-hem_width,False),edge,True),24),(clip_band(band,edge,False),22)]:
      for j in range(1,len(rows)-1):
       polys.append((rows[0][0],rows[j][0],rows[j+1][0]));mids.append(material)
     continue
    polys.append(tuple(k+fc));mids.append(slot)
 # A swept fall of layered black locks, divided into narrower independently weighted tips.
 if adult:
  rng=np.random.default_rng(482);N=18
  for j in range(96):
   a=-1.67+3.34*(j+.5)/96;layer=j%3;length=.39+.15*np.cos(a)+rng.uniform(-.026,.033)-.028*layer
   p=[];uv=[];wt=[];wide=rng.uniform(.013,.024)
   for k in range(N):
    t=k/(N-1);s=smooth(t);group=j//5;phi=a+(.078*np.sin(t*5.2+group*.71)+.018*np.sin(t*8.1+j*.57))*s
    cx=(.106+.024*s+.007*layer)*np.sin(phi)+.012*s*np.sin(4*t+j*.58)
    cy=-(.09+.067*s)*np.cos(phi)-.052*s-.009*layer;cz=1.618+.041*np.cos(a)-length*t
    for q in range(5):
     v=q/4;dx=(v-.5)*2*wide*(.22+.78*np.sin(np.pi*(.06+.90*t))**.5)*(1-t**3)
     p.append((cx+dx*np.cos(phi),cy+dx*np.sin(phi)-.0024*np.sin(v*np.pi),cz-.004*np.sin(v*np.pi)));uv.append((v,1-t))
     h=smooth((t-.25)/.73);wt.append([('J_Bip_C_Head',1-.82*h),('J_Bip_C_UpperChest',.52*h),('J_Bip_C_Chest',.30*h)])
   off=add(p,uv,wt)
   for i in range(N-1):
    for q in range(4):
     j0=off+i*5+q;polys.append((j0,j0+1,j0+6,j0+5));mids.append(17)
 # Preserve the fitted service boots from the previous cut.
 if adult:
  o=old[0];me=o.data;me.calc_loop_triangles();uv0=me.uv_layers.active
  for tri in me.loop_triangles:
   key=me.materials[tri.material_index].name.split('.')[0]
   if not key.startswith('Boot'):continue
   vi=tri.vertices;pts=[tuple(me.vertices[v].co) for v in vi]
   wt=[[(o.vertex_groups[g.group].name,g.weight) for g in me.vertices[v].groups] for v in vi]
   off=add(pts,[uv0.data[l].uv[:] for l in tri.loops],wt);polys.append((off,off+1,off+2));mids.append(18+('BootLeather','BootSole','BootStitch','BootHardware').index(key))
 for o in old:bpy.data.objects.remove(o,do_unlink=True)
 if '--standalone-hands' in sys.argv:
  from relief_hand_surface import refine
  from relief_refuge_tailor import tailor
  tailor(verts,uvs,weights,polys,mids,adult,arm_body)
  refine(verts,uvs,weights,polys,mids)
  refine(verts,uvs,weights,polys,mids,{10,23,24})
 mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],polys);mesh.update()
 ob=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(ob);ob.parent=arm;mod=ob.modifiers.new('Skin','ARMATURE');mod.object=arm
 for i in range(25):mesh.materials.append(bpy.data.materials.new(name+f'_{i:02}'))
 mesh.polygons.foreach_set('material_index',np.array(mids,'i'));mesh.polygons.foreach_set('use_smooth',np.ones(len(polys),bool))
 paint=mesh.color_attributes.new(name='ClothFall',type='FLOAT_COLOR',domain='POINT')
 vv=np.asarray(verts);hem=smooth(((1.00 if adult else .83)-vv[:,2])/(.34 if adult else .30));hair=smooth(((1.64 if adult else 1.38)-vv[:,2])/.20)
 paint.data.foreach_set('color',np.column_stack([hem,hair,.5+.5*np.sin(vv[:,0]*24+vv[:,1]*16),np.ones(len(vv))]).astype('f').ravel())
 uv=mesh.uv_layers.new(name='Wardrobe');vi=np.empty(len(mesh.loops),'i');mesh.loops.foreach_get('vertex_index',vi);uv.data.foreach_set('uv',np.asarray(uvs,'f')[vi].ravel())
 groups={}
 for i,row in enumerate(weights):
  for bone,w in row:
   if w<.00001:continue
   if bone not in groups:groups[bone]=ob.vertex_groups.new(name=bone)
   groups[bone].add([i],w,'REPLACE')
 base=np.array(verts,dtype='f');ob.shape_key_add(name='Basis')
 for n,rows in morph.items():
  k=ob.shape_key_add(name=n);pos=base.copy()
  for j,dp in rows:pos[j:j+len(dp)]+=dp
  k.data.foreach_set('co',pos.ravel())
 bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);arm.select_set(True);bpy.context.view_layer.objects.active=ob
 bpy.ops.export_scene.fbx(filepath=str(D/(('SK_LockNine_' if '--standalone-hands' in sys.argv else 'SK_Refuge_')+name+'.fbx')),use_selection=True,object_types={'ARMATURE','MESH'},use_mesh_modifiers=False,add_leaf_bones=False,bake_anim=False,mesh_smooth_type='FACE',axis_forward='-Y',axis_up='Z')
 print('FITTED CAST',name,len(verts),flush=True)
