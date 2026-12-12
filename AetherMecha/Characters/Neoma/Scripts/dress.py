# Two independently fitted triangular crochet cups over opaque lining.
# Use front-centered angle from the body to continue around either side of the bust.
def bandtop(a): return 1.166+.006*abs(sin(a))+.018*(1-cos(a))*.5
def bandbase(a): return bandtop(a)-.034
for side in [-1,1]:
 def cup(u,v,off):
  # Wedge narrows to a softly rounded apex at the front shoulder-strap attachment.
  peak=side*.69
  a=side*(.009+1.78*u)*(1-v)+peak*v
  lift=.110*(1-.014*(2*u-1)**2)
  z=bandtop(a)-.004+v*lift
  return torso(a,z,off+.0015*sin(pi*u)*sin(pi*v))
 for label,offset,m in [('lining',.0048,'Linen'),('crochet',.0065,'Crochet')]:
  grid('Triangular cup %s %s'%(side,label),lambda u,v:cup(u,v,offset),34,18,m,weights)
 for edge_ in [0,1]:
  cord('Cup bound edge %d %d'%(side,edge_),[cup(edge_,v,.0068) for v in np.linspace(0,1,29)],.0018,'Ivory',weights)
 # Follow the shoulder in the sagittal plane, with signed strap width along x.
 apex=cup(.5,1,.0058)
 back=torso(side*2.28,bandtop(side*2.28)-.002,.006)
 anchorx=side*.089
 frontpts=[apex, front(side*.077,1.293,.005),front(side*.084,1.312,.0038)]
 backpts=[back+Vector((0,.002,.025)),back]
 arc=[]
 for y in np.linspace(frontpts[-1].y,back.y,32):
  hit=tree.ray_cast(Vector((anchorx,y,1.38)),Vector((0,0,-1)),.16)[0]
  if hit is not None: arc.append(hit+Vector((0,0,.0034)))
 path=frontpts+arc+backpts
 for _ in range(2):
  path=[path[0]]+[q for a,b in zip(path,path[1:]) for q in (a.lerp(b,.25),a.lerp(b,.75))]+[path[-1]]
 # Rounded straps are small enough for smooth skin deformation over the shoulders.
 cord('Spaghetti strap %s'%side,path,.0032,'Ivory',weights,sides=9)
grid('Empire back and underbust band',lambda u,v:torso((u-.5)*2*pi,lerp(bandbase((u-.5)*2*pi),bandtop((u-.5)*2*pi),v),.0064),112,8,'Crochet',weights)
for j in range(62):
 a0=2*pi*j/62
 path=[torso(a0+2*pi*t/62,bandbase(a0+2*pi*t/62)-.0066*sin(t*pi),.0081) for t in np.linspace(0,1,10)]
 cord('Crochet scallop %02d'%j,path,.00155,'Ivory',weights,sides=6)
for zfn,name in [(bandtop,'top'),(bandbase,'lower')]:
 cord('Band selvedge '+name,[torso(a,zfn(a),.0072) for a in np.linspace(0,2*pi,125,endpoint=False)],.00175,'Ivory',weights,closed=True)
def skirt(u,v):
 a=(u-.5)*2*pi
 start=torso(a,bandbase(a)+.003,.0046)
 z=lerp(start.z,.682+.006*cos(3*a+.5)+.002*sin(19*a),v)
 flutes=(.006+.007*v)*(sin(pi*min(1,v*2)/2)**.75)*(.65*cos(19*a+.48*v)+.35*cos(27*a-.57*v))
 # Interpolate outward quickly around the seat, then open to a free hem.
 rx=np.interp(v,[0,.22,.49,.72,1],[.107,.138,.169,.181,.198])
 ry=np.interp(v,[0,.22,.49,.72,1],[.079,.10,.127,.135,.147])
 mix=1-(1-v)**7
 x=lerp(start.x,(rx+flutes)*sin(a),mix)
 y=lerp(start.y,-.021-(ry+flutes)*cos(a),mix)
 if z>1.00:
  ray=Vector((x,y+.025,0)); distance=ray.length; ray.normalize()
  hit=tree.ray_cast(Vector((0,-.025,z)),ray,.24)[0]
  if hit is not None:
   need=(hit-Vector((0,-.025,z))).length+.0055
   adjust=max(0,need-distance)
   x+=ray.x*adjust; y+=ray.y*adjust
 return Vector((x,y,z))
def skirtweights(p):
 x,y,z=p
 if z>1.075: return weights(p)
 # Crossfade around the centreline so the intact hem follows both thighs when seated.
 blend=clip((1.063-z)/.254); blend=blend*blend*(3-2*blend)
 # Let the forward quadrant of the hem drop across the lap on a deep knee bend.
 frontness=clip((-.018-y)/.118)
 blend*=1-.18*frontness*clip((.889-z)/.165)
 left=clip(.5+x/.105); left=left*left*(3-2*left)
 return {hips:1-blend,'J_Bip_L_UpperLeg':blend*left*.94,'J_Bip_R_UpperLeg':blend*(1-left)*.94,
         'LH_Mantle_L_1':blend*left*.06,'LH_Mantle_R_1':blend*(1-left)*.06}
grid('Gathered skirt | linen',skirt,160,32,'Linen',skirtweights)
cord('Rolled skirt hem',[skirt(u,1) for u in np.linspace(0,1,180,endpoint=False)],.00185,'Ivory',skirtweights,closed=True)
# Uniform real-world repeat on crochet and skirt. This UV pass is stored in the exports.
for o in cg.objects:
 if o.type=='MESH' and o.data.materials[0] in (M['Crochet'],M['Linen']):
  repeat=(4.,1.) if 'band' in o.name.lower() else ((1.35,1.45) if 'cup' in o.name.lower() else (4.,2.))
  for u in o.data.uv_layers.active.data: u.uv=(u.uv.x*repeat[0],u.uv.y*repeat[1])

# Fitted lining under the short skirt stays in place through low-angle seated shots.
# Slice a copy of the native hips so its topology and leg weights follow the base.
import bmesh
lining=body.copy(); lining.data=body.data.copy(); cg.objects.link(lining)
lining.name='Inner lining | short drawers'
bm=bmesh.new(); bm.from_mesh(lining.data)
def horizontal_cut(height,below):
 inv=lining.matrix_world.inverted()
 origin=inv@Vector((0,0,height))
 normal=(lining.matrix_world.to_3x3().transposed()@Vector((0,0,1))).normalized()
 bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=.00001,plane_co=origin,plane_no=normal,clear_inner=below,clear_outer=not below)
horizontal_cut(.790,True); horizontal_cut(.979,False)
bm.normal_update()
for v in bm.verts: v.co+=v.normal*.0017
bm.to_mesh(lining.data); bm.free()
lining.data.materials.clear(); lining.data.materials.append(M['Ivory'])
inside=body.vertex_groups.new(name='Inside opaque dress')
for v in body.data.vertices:
 p=body.matrix_world@v.co
 if .932<p.z<1.127 and abs(p.x)<.19: inside.add([v.index],1.,'REPLACE')
mask=body.modifiers.new('Dress coverage | full anatomy retained underneath','MASK')
mask.vertex_group=inside.name; mask.invert_vertex_group=True
