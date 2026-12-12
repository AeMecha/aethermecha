"""Construct a continuous crew-neck tee from the weighted native torso and complete the denim and slip-ons."""
shirt=body.copy();shirt.data=body.data.copy();dress_group.objects.link(shirt);shirt.name='Crew-neck tee | cotton jersey';assign(shirt,'Cotton')
bm=bmesh.new();bm.from_mesh(shirt.data);bm.transform(shirt.matrix_world)
bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00003)
def trim(origin,normal):
 bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=.000001,plane_co=origin,plane_no=normal,clear_outer=True)
trim((0,0,.967),(0,0,-1))
for sign in [-1,1]:trim((sign*.305,0,0),(sign,0,0))
def neckcurve(x,y):return 1.449+.19*y+4.0*x*x
for v in bm.verts:v.co.z-=neckcurve(v.co.x,v.co.y)
trim((0,0,0),(0,0,1))
for v in bm.verts:v.co.z+=neckcurve(v.co.x,v.co.y)
# Follow the actual shared shoulder and armpit topology. Introduce fabric ease at the waist and biceps.
for v in bm.verts:
 p=v.co;x,y,z=p;s=1 if x>0 else -1;ax=abs(x)
 arm_mix=smooth((ax-.128)/.079)*smooth((z-1.30)/.055)
 angle=math.atan2(x,-(y+.011))
 # Make the tee follow the ribcage, narrow at the waist, and ease over the hip.
 rx=float(np.interp(z,[.96,1.01,1.08,1.145,1.205,1.28,1.34],
                      [.158,.151,.134,.122,.128,.141,.156]))
 ry=float(np.interp(z,[.96,1.01,1.08,1.145,1.205,1.28,1.34],
                      [.122,.117,.105,.097,.105,.107,.105]))
 fold=(.0017*cos(7*angle+12*z)+.0012*cos(13*angle-21*z))*smooth((1.31-z)/.14)
 rx+=fold; ry+=fold
 k=smooth((1.308-z)/.232)
 grow=1+.0052/max(.046,math.hypot(x,y+.011))
 fit=1/max(.30,math.hypot(x/rx,(y+.011)/ry))
 scale=max(grow,1+(fit-1)*k)
 tx=x*scale;ty=(y+.011)*scale-.011
 ay=y+.006;az=z-1.402;ang=math.atan2(az,ay);rr=max(.015,math.hypot(ay,az))
 ease=.011+.002*sin(3*ang+ax*18)+.002*smooth((ax-.255)/.05)
 p.x=tx*(1-arm_mix)+x*arm_mix
 p.y=ty*(1-arm_mix)+(y+ay*ease/rr)*arm_mix
 p.z=z+(1-arm_mix)*.0031*smooth((z-1.312)/.09)+arm_mix*az*ease/rr
# Smooth the cut topology once while preserving the boundary where the turned hems and rib will attach.
boundary=[e for e in bm.edges if e.is_boundary]
by_vert={}
for e in boundary:
 a0,b0=e.verts
 by_vert.setdefault(a0,set()).add(b0);by_vert.setdefault(b0,set()).add(a0)
loops=[];unused=set(by_vert)
while unused:
 start=unused.pop();path=[start];last=None;cur=start
 while True:
  nxt=next((n for n in by_vert[cur] if n!=last and n in unused),None)
  if nxt is None:break
  unused.remove(nxt);path.append(nxt);last,cur=cur,nxt
 if len(path)>8:loops.append([v.co.copy() for v in path])
bm.transform(shirt.matrix_world.inverted());bm.to_mesh(shirt.data);bm.free()
for f in shirt.data.polygons:f.use_smooth=True
uv=shirt.data.uv_layers.active
for f in shirt.data.polygons:
 for i in f.loop_indices:
  v=shirt.matrix_world@shirt.data.vertices[shirt.data.loops[i].vertex_index].co
  uv.data[i].uv=(4.0*v.x+2.1*v.y,4.0*v.z+1.35*v.y)
shirt_tree=tree(shirt)
def tee_weights(p):return barybind(shirt,shirt_tree,p)
for coords in loops:
 c=sum(coords,Vector())/len(coords)
 if c.z>1.40 and abs(c.x)<.07:
  # Towards the inside of the opening, create a second row to give the rib its width.
  outer=[Vector((p.x*1.11,-.008+(p.y+.008)*1.13,p.z-.0014)) for p in coords]
  inner=[Vector((p.x*.965,-.008+(p.y+.008)*.963,p.z+.0019)) for p in coords]
  ob=a.surface('Ribbed crew collar',[outer,coords,inner], 'CrewRib',tee_weights,True,(9,1));move(ob,dress_group)
  move(a.tube('Crew collar | bound edge',inner,.0016,'CrewRib',tee_weights,7,True),dress_group)
 elif c.z<1.02 or abs(c.x)>.285:
  move(a.tube('Twin-needle hem '+('waist' if c.z<1.02 else ('left' if c.x>0 else 'right')),coords,.0017,'Cotton',tee_weights,7,True),dress_group)
# Narrow the native trouser opening and lift its longer rear corner to rest on the slip-on heel.
for v in pants.data.vertices:
 p=pants.matrix_world@v.co;low=smooth((.49-p.z)/.34)
 cx=.051 if p.x>0 else -.052
 p.x=cx+(p.x-cx)*(1-.085*low);p.y=.017+(p.y-.017)*(1-.085*low)
 p.z+=.019*smooth((.17-p.z)/.088)
 v.co=pants.matrix_world.inverted()@p
ptree=tree(pants)
def denim_weights(p):return barybind(pants,ptree,p)
def hit_at(x,z,back=False,pad=.0014):
 s=1 if back else -1
 h,n,i,d=ptree.ray_cast(Vector((x,.45*s,z)),Vector((0,-s,0)),.9)
 if h is None:raise ValueError(('jeans projection',x,z))
 return h+Vector((0,s*pad,0))
def curve(points,n=6):
 arr=[Vector(p) for p in points];out=[]
 for k in range(len(arr)-1):
  p,q,r,s=arr[max(0,k-1)],arr[k],arr[k+1],arr[min(k+2,len(arr)-1)]
  for j in range(n):
   t=j/n;out.append(.5*(2*q+(-p+r)*t+(2*p-5*q+4*r-s)*t*t+(-p+3*q-3*r+s)*t**3))
 return out+[arr[-1]]
def pipe(n,path,r,m,bind=denim_weights):
 return move(a.tube(n,path,r,m,bind,6),dress_group)
for sign,side in [(1,'L'),(-1,'R')]:
 # Front scoop pockets, right coin pocket, five-sided rear patch pockets and the yoke.
 def line(n,coords,back=False,r=.0011,material='IndigoSeam'):
  path=[hit_at(p.x*sign,p.y,back) for p in curve(coords)]
  pipe(side+' '+n,path,r,material)
 line('front scoop',[(.071,1.074),(.087,1.048),(.113,1.015),(.138,.998)])
 if side=='R':line('coin pocket mouth',[(.096,1.045),(.111,1.044),(.125,1.046)],r=.0013)
 xa,xb=.036,.117
 shape=[(xa,1.03),(xb,1.016),(xb-.003,.957),(.078,.934),(xa+.003,.947)]
 c2=np.mean(shape,axis=0)
 # Interpolate the patch over the actual seat so it stays flush through hip flexion.
 ring=[p for k in range(5) for p in np.linspace(shape[k],shape[(k+1)%5],9,endpoint=False)]
 rows=[[hit_at(sign*(c2[0]+(x-c2[0])*v),c2[1]+(z-c2[1])*v,True,.0015) for x,z in ring] for v in [.008,.25,.50,.75,1.]]
 move(a.surface(side+' back patch pocket',rows,'WashedDenim',denim_weights,True,(1,.7)),dress_group)
 outline=[hit_at(sign*x,z,True,.0021) for x,z in ring];pipe(side+' pocket stitch',outline+[outline[0]],.0008,'Stitch')
 line('back yoke',[(.005,1.033),(.055,1.048),(.104,1.067),(.125,1.071)],True)
 # Outseams follow the outside of each actual leg, including the fitted ankle.
 seam=[]
 for z in np.linspace(.127,1.037,68):
  yy=.005+.015*smooth((.48-z)/.32)
  h=ptree.ray_cast(Vector((sign*.3,yy,z)),Vector((-sign,0,0)),.3)[0]
  if h is not None:seam.append(h+Vector((sign*.0009,0,0)))
 pipe(side+' outseam',seam,.0011,'IndigoSeam')
# Tuck the actual waistband and upper pocket edges beneath the untucked tee.
# Apply the same field to every denim detail so seams stay on their panels.
for part in list(dress_group.objects):
 if part.type!='MESH' or part.data.materials[0] not in [a.MATERIALS[n] for n in ('WashedDenim','IndigoSeam','Stitch')]:continue
 inv=part.matrix_world.inverted()
 for vert in part.data.vertices:
  pos=part.matrix_world@vert.co
  if pos.z<.951:continue
  center=Vector((0,-.011,pos.z));rad=pos-center;length=rad.length
  if length<.001:continue
  rad.normalize()
  h=shirt_tree.ray_cast(center,rad,.3)[0]
  if h is None:continue
  fade=float(smooth((pos.z-.951)/.032))
  limit=(h-center).length-.010
  if length>limit:vert.co=inv@(pos-rad*((length-limit)*fade))
exec((root/'Scripts/slipons.py').read_text())
# Preserve the complete original anatomy in the editable master, occluding covered skin for animation.
inside=body.vertex_groups.new(name='Under everyday clothing')
for v in body.data.vertices:
 p=body.matrix_world@v.co
 # Preserve the whole ankle ring through the opening. Inside the closed
 # canvas toe, tuck the covered instep into the shoe volume.
 if p.z<.139:
  centerx=.051 if p.x>0 else -.052
  f=float(smooth((.139-p.z)/.043))
  rad=math.hypot((p.x-centerx)/.028,(p.y-.026)/.039)
  if rad>1:
   scale=1+(1/rad-1)*f
   p.x=centerx+(p.x-centerx)*scale;p.y=.026+(p.y-.026)*scale
   v.co=body.matrix_world.inverted()@p
 trouser=(.265<p.z<.991 or p.z<.045)
 top=.984<p.z<neckcurve(p.x,p.y)-.014 and abs(p.x)<.294 and p.z<1.483
 if trouser or top:inside.add([v.index],1,'REPLACE')
mask=body.modifiers.new('Clothing coverage','MASK');mask.vertex_group=inside.name;mask.invert_vertex_group=True
