"""Canvas skate slip-ons with a continuous vamp, padded quarters, inset elastic and a flat vulcanized sole."""
def signedpow(x,p):return math.copysign(abs(x)**p,x)
for side,sg in [('L',1),('R',-1)]:
 cx=sg*.052;foot='J_Bip_'+side+'_Foot';toe='J_Bip_'+side+'_ToeBase'
 def bindshoe(p):
  w=float(smooth((-.063-p.y)/.072));return {foot:1-w,toe:w}
 def footprint(t,k=1):
  co=cos(t);sn=sin(t)
  width=.045+.008*math.exp(-((co-.42)/.54)**2)-.003*max(0,-co)
  return Vector((cx+sg*(width*signedpow(sn,.81)-.0024*max(0,co))*k,-.042-.137*signedpow(co,.83)*k,0))
 def solept(t,z,k):
  p=footprint(t,k);p.z=z;return p
 def tube(name,path,r,mat):
  pipe(side+' '+name,path,r,mat,bindshoe)
 def section(name,rows,material,flip=False,repeat=(2,1)):
  o=a.surface(side+' | '+name,rows,material,bindshoe,True,repeat,flip=flip);move(o,dress_group);return o
 angles=np.arange(96)*2*pi/96
 rows=[[solept(t,z,k) for t in angles] for z,k in [(0,.95),(.0013,.979),(.004,1.0),(.019,1.),(.022,.993),(.023,.978)]]
 section('rubber sidewall',rows,'Rubber',sg<0)
 tread=section('waffle tread',[[solept(t,0,k) for t in angles] for k in [.001,.30,.6,.82,.952]],'Tread',sg>0)
 uv=tread.data.uv_layers.active
 for i,l in enumerate(tread.data.loops):
  vertex=tread.data.vertices[l.vertex_index].co;uv.data[i].uv=(vertex.x*12,vertex.y*12)
 for z,k,rr in [(.0042,1.,.00055),(.0196,1.,.00085)]:
  tube('foxing line',[solept(t,z,k) for t in list(angles)+[0]],rr,'Rubber')
 # The toe bumper is bonded to the sidewall, with a fine crosshatched rubber finish.
 front=np.linspace(-1.10,1.10,45)
 bumper=[[solept(t,z,1.004) for t in front] for z in [.0023,.009,.0174]]
 move(a.surface(side+' | toe bumper',bumper,'Rubber',bindshoe,repeat=(1,.2)),dress_group)
 def upper(t,v):
  co=cos(t);sn=sin(t);angle=abs(math.atan2(sn,co))
  forward=max(co,0.); tongue=1-float(smooth((angle-.56)/.40))
  inner=Vector((cx+sg*.0328*sn,.028-.053*co,.077+.010*max(0,-co)+.020*tongue))
  outer=footprint(t,.978);q=v**1.32;p=outer.lerp(inner,q)
  f_front=.19*(1-math.exp(-v*11))+.81*v**1.47
  blend=float(smooth((co-.12)/.66));h=f_front*blend+v**.80*(1-blend)
  p.z=.022+(inner.z-.022)*h
  p.x+=sg*.0014*sn*sin(pi*v)
  return p
 levels=np.linspace(0,1,31)
 upper_mesh=section('single-piece vamp and quarters',[[upper(t,v) for t in angles] for v in levels],'Canvas',sg<0)
 upper_mesh.data.materials.append(a.MATERIALS['Elastic'])
 # One integrated upper. Elastic slits taper to a point below the tongue and expand at the opening.
 for f in upper_mesh.data.polygons:
  row,col=divmod(f.index,len(angles));v=(row+.5)/(len(levels)-1)
  ang=abs(math.atan2(sin(angles[col]+pi/96),cos(angles[col]+pi/96)))
  if v>.56 and (.94+.21*(1-v))<ang<(.94+.21*(1-v)+.39*(v-.56)/.44):
   f.material_index=1
 def projected(t,v,offset=.00062):
  p=upper(t,v);p.x+=sg*sin(t)*offset;p.y-=cos(t)*offset;p.z+=offset*.6;return p
 for flank in [-1,1]:
  throat=[projected(flank*(.94+.21*(1-v)),v) for v in np.linspace(.56,1,20)]
  tube('tongue binding',throat,.00128,'Canvas')
  quarter=[projected(flank*(.94+.21*(1-v)+.39*(v-.56)/.44),v) for v in np.linspace(.56,1,20)]
  tube('quarter facing',quarter,.0012,'Canvas')
  # Edge from elastic to sidewall follows the characteristic curved quarter notch.
  path=[projected(flank*(1.034+.69*t),.56*(1-t)**1.1) for t in np.linspace(0,1,23)]
  tube('quarter stitching',path,.00075,'Canvas')
  heel=[projected(flank*(2.03+.36*v),v) for v in np.linspace(.025,.91,21)]
  tube('heel counter seam',heel,.00075,'Canvas')
 # Padded collar ends at both gores. The rolled tongue has its own thin rim.
 rind=[upper(t,1) for t in np.linspace(1.33,2*pi-1.33,67)]
 tube('padded collar',rind,.0035,'Canvas')
 tube('rolled tongue top',[upper(t,1) for t in np.linspace(-.94,.94,30)],.0017,'Canvas')
 rim=[upper(t,1) for t in angles]
 section('back of collar',[rim,[Vector((cx+(p.x-cx)*.94,.024+(p.y-.024)*.92,p.z-.004)) for p in rim],
   [Vector((cx+(p.x-cx)*.90,.024+(p.y-.024)*.87,p.z-.016)) for p in rim]],'Elastic',sg>0)
