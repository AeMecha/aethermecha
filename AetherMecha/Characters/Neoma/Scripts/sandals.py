# Flat soles are lofted through an asymmetric footprint, with a bevel and pale footbed.

for side,s in [('L',1),('R',-1)]:
 foot='J_Bip_'+side+'_Foot'; toe='J_Bip_'+side+'_ToeBase'
 def bindfoot(p):
  t=clip((-.056-p[1])/.045)
  return {foot:1-t,toe:t}
 ys=[-.139,-.136,-.129,-.117,-.095,-.069,-.043,-.005,.025,.054,.070,.078,.080]
 inner=[.030,.021,.015,.011,.009,.009,.009,.014,.015,.019,.024,.033,.044]
 outer=[.033,.047,.062,.076,.085,.090,.091,.084,.080,.076,.068,.057,.0448]
 ys=[y+.011*clip((-.07-y)/.065) for y in ys]
 coords=[(s*x,y) for x,y in zip(inner,ys)]+[(s*x,y) for x,y in zip(outer[::-1],ys[::-1])]
 for title,mat_,bottom,top in [('Heel-to-toe outsole','Sole',0,.007),('Padded white footbed','Leather',.006,.0115)]:
  pts=[]; fs=[]; n=len(coords)
  for h,shrink in [(bottom,.972),(bottom+.0014,1.),(top-.0014,1.),(top,.972)]:
   for x,y in coords: pts.append((s*.047+(x-s*.047)*shrink,-.023+(y+.023)*shrink,h))
  for k in range(3):
   for i in range(n): fs.append((k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i))
  # Top and underside are triangle strips; each section can flex with the toes.
  for k in [0,3]:
   for i in range(len(ys)-1): fs.append(tuple(k*n+j for j in (i,i+1,n-2-i,n-1-i)))
  mesh(side+' '+title,pts,fs,mat_,bindfoot,collection=ca)
 for k,(y0,width) in enumerate([(-.080,.009),(-.048,.010)]):
  def strap(u,v):
   y=y0+(v-.5)*width+.013*(u-.5)
   xi=float(np.interp(y,ys,inner))+.0005; xo=float(np.interp(y,ys,outer))-.0005
   x=lerp(xi,xo,u); 
   hit=tree.ray_cast(Vector((s*x,y,.105)),Vector((0,0,-1)),.11)[0]
   approx=.010+.025*(sin(pi*u)**.48)
   z=max(approx,(hit.z+.0029 if hit is not None else .010))
   return (s*x,y,z)
  grid(side+' leather forefoot strap '+str(k+1),strap,36,6,'Leather',bindfoot,ca)
 def ank(u,v):
  a=2*pi*u; z=.099+.011*v
  center=Vector((s*.046,.017,z))
  ray=Vector((sin(a),-cos(a),0))
  hit=tree.ray_cast(center,ray,.09)[0]
  return (hit if hit is not None else center+ray*.035)+ray*.0028
 grid(side+' ankle strap',ank,60,4,'Leather',foot,ca)
 for k in [-1,1]:
  def quarter(u,v):
   z=lerp(.103,.010,v)
   y=lerp(.025,.058,v)+(u-.5)*.009
   origin=Vector((s*.046,y,z)); ray=Vector((s*k,0,0))
   hit=tree.ray_cast(origin,ray,.065)[0]
   if hit is None: hit=origin+ray*lerp(.029,.018,v)
   return hit+ray*.0028
  grid(side+' backstay '+str(k),quarter,3,20,'Leather',foot,ca)
 anchor=ank(.25 if s==1 else .75,.53)
 pts=[anchor+Vector((.0005*s,y,z)) for y,z in [(-.006,-.0048),(.006,-.0048),(.006,.0048),(-.006,.0048)]]
 cord(side+' ankle buckle',pts,.0012,'Clasp',foot,ca,closed=True)
