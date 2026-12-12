"""Build the dream close-up from Jay’s editable Earth master, preserving his facial shapes and existing rig."""
from pathlib import Path
import bpy,bmesh,math,json
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from random import Random

who='Jay'
dest=Path(__file__).resolve().parents[1]/'Source'
arm=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
face=bpy.data.objects['Face'];body=bpy.data.objects['Body'];shirt=bpy.data.objects['Crew-neck tee | cotton jersey']
parts=[o for o in bpy.context.scene.objects if o.type=='MESH']
arm.hide_set(False);arm.data.pose_position='REST'
def smooth(x):
 x=min(max(float(x),0.),1.);return x*x*(3-2*x)
def world(o,v):return o.matrix_world@v.co
def set_world(o,v,p):v.co=o.matrix_world.inverted()@p
def reset_weights(o,i,items):
 for g in list(o.data.vertices[i].groups):
  if o.vertex_groups[g.group].name.startswith('J_'):o.vertex_groups[g.group].remove([i])
 for n,val in items.items():
  if val>1e-5:(o.vertex_groups.get(n) or o.vertex_groups.new(name=n)).add([i],val,'REPLACE')
def skin(o):
 for v in o.data.vertices:
  x,y,z=world(o,v);ax=abs(x);side='L' if x>0 else 'R'
  if 1.32<z<1.52 and .55<ax<.666:
   wrist=smooth((ax-.579)/.075);reset_weights(o,v.index,{'J_Bip_'+side+'_Hand':wrist,'J_Bip_'+side+'_LowerArm':1-wrist})
  elif (1.39<z<1.513 and ax<.116):
   # Both sides of the neck opening share a smooth chest-to-neck influence field.
   k=smooth((z-1.398)/.111);s=.11*smooth((ax-.046)/.070)*(1.-.6*k)
   neck=.72*k*k;reset_weights(o,v.index,{'J_Bip_C_UpperChest':1-neck-s,'J_Bip_C_Neck':neck,'J_Bip_'+side+'_Shoulder':s})
  elif o==shirt and ax>.241:
   k=smooth((ax-.241)/.058)
   if k:
    orig={o.vertex_groups[g.group].name:g.weight*(1-k) for g in v.groups if o.vertex_groups[g.group].name.startswith('J_')}
    n='J_Bip_'+side+'_UpperArm';orig[n]=orig.get(n,0)+k;den=sum(orig.values());reset_weights(o,v.index,{q:v/den for q,v in orig.items()})
for o in parts:
 o.hide_set(False)
 uv=o.data.uv_layers
 active=next((l for l in uv if l.active_render),None) or uv.active
 for l in list(uv):
  if l.name!=active.name:uv.remove(l)
 active.name='Surface'
 for mod in list(o.modifiers):
  if mod.type=='NODES':o.modifiers.remove(mod)
# The old coverage mask ended at the hem and showed its zig-zag edge through the sleeve.
covered=body.vertex_groups['Under everyday clothing']
for v in body.data.vertices:
 x,y,z=world(body,v)
 if z>1.395 and abs(x)<.132 or z>1.31 and abs(x)>.245:covered.remove([v.index])
bpy.context.view_layer.objects.active=body
for mod in list(body.modifiers):
 if mod.type=='MASK':bpy.ops.object.modifier_apply(modifier=mod.name)
bm=bmesh.new();bm.from_mesh(body.data);bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=.000035);bm.to_mesh(body.data);bm.free()
skin(body);skin(shirt)
# The original collar and seams trace a polygonal cut. Replace them with turned bands
# generated directly from the refined garment openings and their exact skin weights.
for o in list(parts):
 if o.name.startswith(('Ribbed crew collar','Crew collar | bound edge','Twin-needle hem')):
  parts.remove(o);bpy.data.objects.remove(o,do_unlink=True)
for v in shirt.data.vertices:
 p=world(shirt,v); ax=abs(p.x)
 if .14<ax<.304:
  a=math.atan2(p.z-1.40,p.y+.007)
  delta=.0028*math.sin(2.7*a+ax*56.)*smooth((ax-.14)/.04)*smooth((.307-ax)/.04)
  p.z+=delta*math.sin(a);p.y+=delta*math.cos(a);set_world(shirt,v,p)

def refine(ob,levels,pinned):
    # Pin the open seams joining the neck to the face and layered eyelid/mouth boundaries.
    mesh=ob.data
    bm=bmesh.new();bm.from_mesh(mesh)
    pin=bm.verts.layers.float.get('crease_vert') or bm.verts.layers.float.new('crease_vert')
    for v in bm.verts:
        v[pin]=1. if v.is_boundary and pinned else 0.
    # Editing the Basis via BMesh would round-trip and rename the shape-key datablocks.
    weights=[v[pin] for v in bm.verts];bm.free()
    crease=mesh.attributes.get('crease_vert') or mesh.attributes.new('crease_vert','FLOAT','POINT')
    crease.data.foreach_set('value',weights)
    for mod in ob.modifiers:mod.show_viewport=False
    sub=ob.modifiers.new('Portrait curvature','SUBSURF')
    sub.levels=levels;sub.subdivision_type='CATMULL_CLARK';sub.uv_smooth='PRESERVE_BOUNDARIES'
    keys=list(mesh.shape_keys.key_blocks) if mesh.shape_keys else []
    ob.show_only_shape_key=True;ob.active_shape_key_index=0
    graph=bpy.context.evaluated_depsgraph_get()
    bpy.context.view_layer.update()
    refined=bpy.data.meshes.new_from_object(ob.evaluated_get(graph),preserve_all_data_layers=True,depsgraph=graph)
    targets=[]
    for index,block in enumerate(keys[1:],1):
        ob.active_shape_key_index=index
        bpy.context.view_layer.update()
        evaluated=ob.evaluated_get(graph).data
        pts=np.empty(len(refined.vertices)*3,dtype=np.float32)
        assert len(evaluated.vertices)*3==len(pts)
        evaluated.vertices.foreach_get('co',pts);targets.append((block.name,pts))
    ob.active_shape_key_index=0;ob.show_only_shape_key=False
    ob.modifiers.remove(sub)
    ob.data=refined
    if targets:
        ob.shape_key_add(name='Basis',from_mix=False)
        for name,pts in targets:
            ob.shape_key_add(name=name,from_mix=False).data.foreach_set('co',pts)
    for mod in ob.modifiers:mod.show_viewport=True
    for poly in refined.polygons:poly.use_smooth=True
    print('PORTRAIT_CURVATURE',who,ob.name,len(mesh.vertices),len(refined.vertices),len(targets),flush=True)
refine(face,1,True)
refine(body,2,False)
# Remove the buried shoulder skin only after subdivision. The dense cut can sit safely
# inside the neck facing and sleeve returns without leaving coarse triangular gaps.
bm=bmesh.new();bm.from_mesh(body.data)
# Keep the intact throat as a UV and contour reference before opening the join.
neck_source_points=[world(body,v) for v in body.data.vertices]
neck_faces=[tuple(p.vertices) for p in body.data.polygons]
neck_uv=[[body.data.uv_layers.active.data[k].uv.copy() for k in p.loop_indices] for p in body.data.polygons]
neck_ref=BVHTree.FromPolygons(neck_source_points,neck_faces)
join_z=1.483
slice_geom=[v for v in bm.verts if abs((body.matrix_world@v.co).x)<.110 and abs((body.matrix_world@v.co).z-join_z)<.025]
near=set(slice_geom)
slice_geom+= [e for e in bm.edges if all(v in near for v in e.verts)]
slice_geom+= [f for f in bm.faces if all(v in near for v in f.verts)]
bmesh.ops.bisect_plane(bm,geom=slice_geom,dist=.0000005,plane_co=body.matrix_world.inverted()@Vector((0,0,join_z)),plane_no=Vector((0,0,1)))
buried=[]
for f in bm.faces:
 p=body.matrix_world@f.calc_center_median();ax=abs(p.x)
 if 1.410<p.z<join_z-.0000001 and ax<.112:
  buried.append(f);continue
 if 1.145<p.z<1.51 and .074<ax<.280:
  buried.append(f)
 elif 1.24<p.z<1.466 and ax<=.074:
  a=math.atan2(p.y+.0007,p.x)
  if p.z<1.460+.009*math.sin(a) and math.hypot(p.x,p.y+.0007)>.062:
   buried.append(f)
bmesh.ops.delete(bm,geom=buried,context='FACES');bm.to_mesh(body.data);bm.free()
refine(shirt,2,False)
def create_part(name,pts,faces,bindings,mat,uvs):
 m=bpy.data.meshes.new(name);m.from_pydata(pts,[],faces);m.update()
 o=bpy.data.objects.new(name,m);bpy.context.collection.objects.link(o);o.parent=arm;o.matrix_parent_inverse=arm.matrix_world.inverted()
 m.materials.append(mat);uv=m.uv_layers.new(name='Surface')
 for lp in m.loops:uv.data[lp.index].uv=uvs[lp.vertex_index]
 for i,g in enumerate(bindings):
  for n,z in g.items():(o.vertex_groups.get(n) or o.vertex_groups.new(name=n)).add([i],z,'REPLACE')
 for p in m.polygons:p.use_smooth=True
 mod=o.modifiers.new('Jay skeleton','ARMATURE');mod.object=arm;parts.append(o)
 return o
def open_rings(o):
 bm=bmesh.new();bm.from_mesh(o.data);bm.verts.ensure_lookup_table();todo={v for v in bm.verts if v.is_boundary}
 while todo:
  v=todo.pop();loop=[v.index]
  while True:
   candidates=[e.other_vert(v) for e in v.link_edges if e.is_boundary and e.other_vert(v) in todo]
   if not candidates:break
   v=candidates[0];todo.remove(v);loop.append(v.index)
  yield loop
 bm.free()
# Fair the original neck cut in angular coordinates. It was cut through a
# triangulated torso and inherited two front-facing dips under the jaw.
rings=list(open_rings(shirt))
neck_ids=next(loop for loop in rings if len(loop)>100 and sum(world(shirt,shirt.data.vertices[i]).z for i in loop)/len(loop)>1.43)
import heapq
verts=shirt.data.vertices;adj=[[] for v in verts]
for edge in shirt.data.edges:
 a,b=edge.vertices;cost=(verts[a].co-verts[b].co).length
 adj[a].append((b,cost));adj[b].append((a,cost))
todo=[];distance={};source={}
for idx in neck_ids:
 heapq.heappush(todo,(0.,idx));distance[idx]=0.;source[idx]=idx
offset={}
for idx in neck_ids:
 old=world(shirt,verts[idx]);th=math.atan2(old.y+.0007,old.x);cs,sn=math.cos(th),math.sin(th)
 rad=1./math.hypot(cs/.067,sn/(.0505+.0025*sn))
 new=Vector((rad*cs,-.0007+rad*sn,1.4518+.0112*sn+.0108*cs*cs))
 offset[idx]=new-old
while todo:
 d,idx=heapq.heappop(todo)
 if d!=distance[idx]:continue
 for j,cost in adj[idx]:
  nd=d+cost
  if nd<.048 and nd<distance.get(j,1.):
   distance[j]=nd;source[j]=source[idx];heapq.heappush(todo,(nd,j))
for idx,d in distance.items():
 v=verts[idx];p=world(shirt,v)+offset[source[idx]]*(1.-smooth(d/.048));set_world(shirt,v,p)
 # The knit and its supporting chest share a smooth chest/neck weighting field.
 k=smooth((p.z-1.398)/.111);side='L' if p.x>0 else 'R'
 shoulder=.11*smooth((abs(p.x)-.046)/.070)*(1.-.6*k);nk=.72*k*k
 target={'J_Bip_C_UpperChest':1.-nk-shoulder,'J_Bip_C_Neck':nk,'J_Bip_'+side+'_Shoulder':shoulder}
 old={shirt.vertex_groups[g.group].name:g.weight for g in v.groups if shirt.vertex_groups[g.group].name.startswith('J_')}
 f=1.-smooth(d/.045);reset_weights(shirt,idx,{n:(1-f)*old.get(n,0)+f*target.get(n,0) for n in old.keys()|target.keys()})
for loop in rings:
 verts=shirt.data.vertices;pts=[world(shirt,verts[i]) for i in loop];center=sum(pts,Vector())/len(pts)
 neck=center.z>1.4 and abs(center.x)<.09;sleeve=abs(center.x)>.25
 rows=[];weights=[];uvs=[]
 for j,i in enumerate(loop):
  v=verts[i];p=pts[j];g={shirt.vertex_groups[k.group].name:k.weight for k in v.groups if k.weight>1e-5}
  if neck:
   collar_indices=loop
   radial=Vector((p.x-center.x,p.y-center.y,0)).normalized()
   offsets=[(.009,-.0035),(.006,-.0002),(.001,.0028),(-.002,.0025),(-.003,-.0015)]
   row=[p+radial*r+Vector((0,0,z)) for r,z in offsets];mat='JayPre_CrewRib'
  elif sleeve:
   sign=1 if center.x>0 else -1;radial=Vector((0,p.y-center.y,p.z-center.z)).normalized()
   row=[p+Vector((sign*x,0,0))+radial*y for x,y in [(-.007,.0011),(-.004,.0018),(0,.0008),(.001,-.0006),(-.0006,-.0027)]];mat='JayPre_Cotton'
  else:
   radial=Vector((p.x,p.y-center.y,0)).normalized();row=[p+radial*r+Vector((0,0,z)) for r,z in [(.001,.006),(.0016,.003),(.0007,0),(-.001,0),(-.002,.002)]];mat='JayPre_Cotton'
  rows.extend(row);weights.extend([g]*5);uvs.extend([(j/len(loop)*8,k/4) for k in range(5)])
 quads=[(j*5+k,((j+1)%len(loop))*5+k,((j+1)%len(loop))*5+k+1,j*5+k+1) for j in range(len(loop)) for k in range(4)]
 garment=create_part('Turned '+('crew collar' if neck else 'sleeve' if sleeve else 'waist'),rows,quads,weights,bpy.data.materials[mat],uvs)
# Following the actual hand surface gives a shallow, curved nail bed at the end of each phalanx.
verts=[world(body,v) for v in body.data.vertices]
tree=BVHTree.FromPolygons(verts,[tuple(p.vertices) for p in body.data.polygons])
# The shirt has one continuous, weighted binding along its actual opening.
# Preserve the exposed throat inside it; a second radial facing folds into the
# front chest when the head tips down in the prone performance.
# Sew a short neck insert between two real mesh boundaries. Both sides of
# either seam inherit the same position and bone weights at every boundary key.
# This prevents the skin and shirt crossing as the head leans forward.
from bisect import bisect_right
from mathutils.geometry import barycentric_transform
def seam_ring(ob,ids):
 ring=[]
 for index in ids:
  v=ob.data.vertices[index];pos=world(ob,v);theta=math.atan2(pos.y+.0007,pos.x)%(2*math.pi)
  weights={ob.vertex_groups[k.group].name:k.weight for k in v.groups if ob.vertex_groups[k.group].name.startswith('J_')}
  ring.append((theta,pos,weights))
 return sorted(ring,key=lambda x:x[0])
rim=seam_ring(shirt,collar_indices)
top_ids=[v.index for v in body.data.vertices if abs(world(body,v).z-join_z)<.000002 and abs(world(body,v).x)<.088]
top=seam_ring(body,top_ids);assert len(top)>45,len(top)
def blend_groups(a,b,t):
 return {n:a.get(n,0)*(1-t)+b.get(n,0)*t for n in a.keys()|b.keys()}
def interpolate_ring(ring,theta):
 angles=[q[0] for q in ring];i=bisect_right(angles,theta)
 a=ring[(i-1)%len(ring)];b=ring[i%len(ring)]
 if abs(a[0]-theta)<1e-7:return a[1],a[2]
 progress=(theta-a[0])%(2*math.pi);span=(b[0]-a[0])%(2*math.pi);t=progress/max(.0000001,span)
 return a[1].lerp(b[1],t),blend_groups(a[2],b[2],t)
theta=sorted(set(round(q[0],8) for q in top+rim));positions=[];weights=[];faces=[];skin_normals=[]
steps=5
for j,angle in enumerate(theta):
 lo,lower=interpolate_ring(rim,angle);hi,upper=interpolate_ring(top,angle)
 radial=Vector((math.cos(angle),math.sin(angle),0))
 for row in range(steps+1):
  f=row/steps;v=lo.lerp(hi,f)
  # Sink the bottom hem just under the inside return of the knit binding.
  v-=radial*(.0013*(1-f)+.0015*math.sin(f*math.pi))
  if row==0:v.z-=.0009
  positions.append(v);weights.append(blend_groups(lower,upper,f))
  n=Vector((math.cos(angle)*.76,math.sin(angle),.15+.18*math.cos(angle)**2)).normalized()
  top_normal=neck_ref.find_nearest(hi)[1];skin_normals.append(tuple(n.lerp(top_normal,smooth(f)*.83).normalized()))
 for row in range(steps):
  next_j=(j+1)%len(theta)
  faces.append((j*(steps+1)+row,next_j*(steps+1)+row,next_j*(steps+1)+row+1,j*(steps+1)+row+1))
insert=create_part('Skin at continuous crew neck',positions,faces,weights,body.data.materials[0],[(0,0)]*len(positions))
insert.data.normals_split_custom_set_from_vertices(skin_normals)
layer=insert.data.uv_layers.active
for poly in insert.data.polygons:
 center=sum((positions[v] for v in poly.vertices),Vector())/len(poly.vertices)
 _,_,idx,_=neck_ref.find_nearest(center)
 tri=[neck_source_points[k] for k in neck_faces[idx][:3]];uv3=[Vector((q.x,q.y,0)) for q in neck_uv[idx][:3]]
 for k in poly.loop_indices:
  uv=barycentric_transform(positions[insert.data.loops[k].vertex_index],*tri,*uv3);layer.data[k].uv=(uv.x,uv.y)
nailmat=bpy.data.materials.new('JayPre_Nails');nailmat.diffuse_color=(.62,.38,.32,1)
for side in ['L','R']:
 for finger in ['Thumb','Index','Middle','Ring','Little']:
  n=f'J_Bip_{side}_{finger}3';b=arm.data.bones[n]
  a=arm.matrix_world@b.head_local;tip=arm.matrix_world@b.tail_local;along=(tip-a).normalized();lateral=along.cross(Vector((0,0,1))).normalized();center=a.lerp(tip,.49)
  pts=[];uvs=[];fs=[]
  for radius in [0,.49,1.]:
   for j in range(14):
    angle=j*2*math.pi/14;q=center+along*(radius*.0054*math.cos(angle))+lateral*(radius*(.00265 if finger=='Little' else .00325)*math.sin(angle))
    hit=tree.ray_cast(q+Vector((0,0,.026)),Vector((0,0,-1)),.055)[0]
    if hit is None:break
    pts.append(hit+Vector((0,0,.00022+.00015*(1-radius))));uvs.append((.5+.48*radius*math.cos(angle),.5+.48*radius*math.sin(angle)))
  if len(pts)!=42:continue
  for j in range(14):fs.append((0,14+j,14+(j+1)%14));fs.append((14+j,28+j,28+(j+1)%14,14+(j+1)%14))
  create_part(n+' nail',pts,fs,[{n:1.}]*42,nailmat,uvs)
# Refine the taper of the existing 32-row clumps; the solid scalp and all roots stay attached.
locks=[o for o in parts if o.name.startswith(('Fringe |','Crown |','Occipital layer'))]
for idx,o in enumerate(locks):
 vv=o.data.vertices;phase=idx*1.73;front=o.name.startswith('Fringe')
 assert len(vv)==288
 for j in range(32):
  t=j/31;row=[world(o,vv[j*9+i]) for i in range(9)];mid=row[4]
  radial=Vector((mid.x,mid.y-.003,.35*(mid.z-1.643))).normalized()
  wing=(row[-1]-row[0]).normalized()
  for i,p in enumerate(row):
   u=(i-4)/4;v=vv[j*9+i]
   thin=1.-(.16+.13*math.sin(phase))*smooth((t-.52)/.48)
   bend=math.sin(t*2.7+phase)*.0017*t*t
   p=mid+(p-mid)*thin+wing*bend+radial*(.0017*t*t+.0009*(1.-u*u)*math.sin(math.pi*t))
   if front:p.z+=.0023*t*t
   set_world(o,v,p)
   for g in list(v.groups):
    name=o.vertex_groups[g.group].name
    if name.startswith('Hair') and g.weight>0:
     h=min(.75,g.weight+.29*t*t);o.vertex_groups[g.group].add([v.index],h,'REPLACE');o.vertex_groups['J_Bip_C_Head'].add([v.index],1-h,'REPLACE')
 if idx%6==2:
  f=o.copy();f.data=o.data.copy();bpy.context.collection.objects.link(f);f.name='Secondary wisp '+o.name;parts.append(f)
  for j in range(32):
   t=j/31;row=[world(o,vv[j*9+i]) for i in range(9)];mid=row[4];wing=(row[-1]-row[0]).normalized()
   radial=Vector((mid.x,mid.y-.003,.42*(mid.z-1.643))).normalized();sign=1 if idx%2 else -1
   for i in range(9):
    p=mid+.27*(row[i]-mid)+sign*(row[8]-mid)*(.38+.51*t)+radial*(.0002+.0027*math.sin(t*math.pi))+wing*(.0024*math.sin(t*3.+phase)*t)
    p.z-=.0039*t*t;set_world(f,f.data.vertices[j*9+i],p)

def loose_fibers():
    """Follow the editable hair cards and inherit their bind weights along each strand."""
    rng=Random(103 if who=='Neoma' else 191)
    geometry=[];faces=[];weights=[];uvs=[]
    for card in parts:
        n=card.name
        if who=='Neoma':
            match=n.startswith(('Combed half-up','Loose back layer','Temple taper','Half ponytail'))
        else:match=n.startswith(('Fringe |','Occipital layer'))
        if not match or rng.random()>.58:continue
        data=card.data
        layer=data.uv_layers.active
        uv=np.zeros((len(data.vertices),2))
        for lp in data.loops:uv[lp.vertex_index]=layer.data[lp.index].uv
        # Locate a longitudinal isoparametric curve on the outside of this card.
        us=np.unique(uv[:,0]);vs=np.unique(uv[:,1])
        if len(us)<3 or len(vs)<8 or len(us)*len(vs)!=len(data.vertices):continue
        col=us[rng.choice([1,len(us)-2])]
        ids=sorted(np.flatnonzero(abs(uv[:,0]-col)<1e-6),key=lambda i:uv[i,1])
        amplitude=rng.uniform(.0019,.0059);phase=rng.random()*5
        side=1 if col>.5 else -1
        for j,idx in enumerate(ids):
            v=data.vertices[int(idx)];point=card.matrix_world@v.co
            before=card.matrix_world@data.vertices[int(ids[max(0,j-1)])].co
            after=card.matrix_world@data.vertices[int(ids[min(j+1,len(ids)-1)])].co
            tangent=(after-before).normalized()
            normal=(card.matrix_world.to_3x3()@v.normal).normalized()
            wing=tangent.cross(normal).normalized()
            t=j/(len(ids)-1);arc=math.sin(t*math.pi)**.8
            point+=normal*(.0004+amplitude*arc)+wing*(side*arc*(.002+.0025*math.sin(t*3+phase)))
            radius=(.00018+.00036*arc)*min(1.,(1.-t)*12+.07)
            g={card.vertex_groups[j.group].name:j.weight for j in v.groups}
            for ring in range(3):
                a=2*math.pi*ring/3
                geometry.append(point+radius*(normal*math.cos(a)+wing*math.sin(a)));weights.append(g);uvs.append((ring/3,t))
            k=len(geometry)-3
            if j:
                for ring in range(3):faces.append((k-3+ring,k-3+(ring+1)%3,k+(ring+1)%3,k+ring))
    if not geometry:return
    m=bpy.data.meshes.new('Fine hair at the temples and crown');m.from_pydata(geometry,[],faces);m.update()
    ob=bpy.data.objects.new(m.name,m);bpy.context.collection.objects.link(ob);ob.parent=arm
    ob.matrix_parent_inverse=arm.matrix_world.inverted()
    m.materials.append(bpy.data.materials['NM_Champagne' if who=='Neoma' else 'JayPre_Lock'])
    layer=m.uv_layers.new(name='Surface')
    for lp in m.loops:layer.data[lp.index].uv=uvs[lp.vertex_index]
    for i,g in enumerate(weights):
        for name,w in g.items():
            group=ob.vertex_groups.get(name) or ob.vertex_groups.new(name=name);group.add([i],w,'REPLACE')
    for poly in m.polygons:poly.use_smooth=True
    parts.append(ob)
    print('FINE_FIBERS',who,len(geometry),flush=True)
loose_fibers()

# Adjacent cards belong to the same rounded mass of hair. Blend their normals across
# the crown while retaining the actual free ends and the individual strand textures.
for card in parts:
    if not card.name.startswith(('Combed half-up','Swept hairline','Loose back layer','Fringe |','Crown |','Covered crown','Occipital layer')):
        continue
    center=Vector((0,.012,1.504)) if who=='Neoma' else Vector((0,.003,1.643))
    radii=(.102,.113,.132) if who=='Neoma' else (.116,.126,.133)
    rot=card.matrix_world.to_quaternion();values=[]
    for v in card.data.vertices:
        offset=card.matrix_world@v.co-center
        envelope=rot.inverted()@Vector([offset[j]/radii[j]**2 for j in range(3)]).normalized()
        old=v.normal.copy()
        if old.dot(envelope)<0:envelope.negate()
        factor=.78 if who=='Neoma' else .58
        factor*=max(0.,min(1.,(offset.z+.092)/.065))
        values.append(old.lerp(envelope,factor).normalized())
    card.data.normals_split_custom_set_from_vertices(values)
def join(objects,active):
    bpy.ops.object.select_all(action='DESELECT')
    for ob in objects:ob.select_set(True)
    bpy.context.view_layer.objects.active=active
    bpy.ops.object.join()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(dest/'Jay_OpeningCinema_v4.blend'),compress=True)
join([ob for ob in parts if ob!=face],body)
join([body,face],face)
face.name='JayPreAetherMecha' if who=='Jay' else 'Neoma'
face.data.name=face.name
arm.select_set(True);face.select_set(True)
bpy.context.view_layer.objects.active=face
assert bpy.ops.export_scene.fbx(filepath=str(dest/'SK_Jay_OpeningCinema_v4.fbx'),use_selection=True,object_types={'MESH','ARMATURE'},bake_anim=False,add_leaf_bones=False,use_mesh_modifiers=False,mesh_smooth_type='FACE',axis_forward='-Y',axis_up='Z',path_mode='STRIP')=={'FINISHED'}
