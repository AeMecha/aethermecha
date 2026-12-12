"""Light and photograph the charge using the measured soundtrack envelope, in the forearm's moving space."""
import json,math,unreal as u
from pathlib import Path
from relief_cues import N,CHARGE_FRAME,DISCHARGE_FRAME,ramp
D=Path(__file__).resolve().parents[1]/'Source/Relief';envelopes=json.loads((D/'ArcEnvelope.json').read_text())
def levels(t):
 f=int(round(t*24));ch=f-CHARGE_FRAME;fi=f-DISCHARGE_FRAME
 q=0 if ch<0 else (ramp(ch,0,117)*.80+(.19*envelopes['Charge'][min(ch,len(envelopes['Charge'])-1)])*ramp(ch,0,10))*(1-ramp(fi,0,10))
 burn=0 if fi<0 or fi>=33 else (.76+.24*envelopes['Discharge'][fi])*ramp(fi,-1,2)*(1-ramp(fi,27,33))
 q+=ramp(f,481,516)*(1-ramp(f,526,544))*(.87+.065*math.sin(f*1.27))
 return q,burn
def build(g,mount,ends):
 sample,light,intensity,mesh,seq,load,B,D=[g[k] for k in ('sample','light','intensity','mesh','seq','load','B','D')];V=u.Vector
 mpc=seq.add_track(u.MovieSceneMaterialParameterCollectionTrack);mpc.set_editor_property('mpc',load(D+'/MPC_LockNinePlasma'));s=mpc.add_section();s.set_range(0,N);fps=seq.get_tick_resolution()
 for f in sorted({0,N-1,*range(CHARGE_FRAME-1,545)}):
  q,b=levels(f/24)
  for name,val in [('Excitation',q),('Discharge',b),('Seconds',f/24)]:
   s.add_scalar_parameter_key(name,u.FrameNumber(round(f*fps.numerator/(24*fps.denominator))),val,u.MovieSceneKeyInterpolation.LINEAR)
 def local(t,p):
  x,y,z,r,pt,yaw=mount(t);return V(x,y,z)+u.Rotator(roll=r,pitch=pt,yaw=yaw).quaternion().rotate_vector(V(*p))
 for name,radius in [('Core',1.55),('Halo',9.4),('Thread',4.75)]:
  ob=mesh('Extraction arc | '+name,D+'/SM_Line_IonColumn',material=D+'/M_Arc_'+name);ob.static_mesh_component.set_cast_shadow(False)
  def column(t,radius=radius):
   a,b=ends(t);a,b=V(*a),V(*b);d=(b-a)*max(.001,ramp(t*24,DISCHARGE_FRAME-1,DISCHARGE_FRAME+2));mid=a+d*.5;r=u.MathLibrary.make_rot_from_z(d);return (*mid.to_tuple(),r.roll,r.pitch,r.yaw,.02*radius,.02*radius,max(.0001,d.length()*.01))
  sample(ob,column,1)
 for name,offset,color,am,bm,rad in [('Exciter',(2,129,15),(.96,.20,.016),109,150,205),('Lip bounce',(13,170,13),(1,.38,.035),113,435,315)]:
  o=light('Extraction arc | '+name,(0,0,0),color,0,rad);sample(o,lambda t,p=offset:(*local(t,p).to_tuple(),0,0,0),2)
  intensity(o,[(f,am*levels(f/24)[0]+bm*levels(f/24)[1]) for f in sorted({0,N-1,*range(CHARGE_FRAME-1,545)})])
 for j,frac in enumerate((.34,.73,1.)):
  o=light('Arc reflected off flood | '+str(j),(0,0,0),(1,.215,.018) if j<2 else (1,.36,.038),0,320 if j<2 else 450)
  if j==2:o.light_component.set_lighting_channels(True,True,False)
  def where(t,g=frac):
   a,b=ends(t);p=V(*a)+(V(*b)-V(*a))*g;return (*p.to_tuple(),0,0,0)
  sample(o,where,2);intensity(o,[(f,levels(f/24)[1]*(310 if j<2 else 525)) for f in sorted({0,N-1,*range(DISCHARGE_FRAME-1,DISCHARGE_FRAME+76)})])
 from relief_afterheat import burning_rail
 burning_rail(g)
 from relief_heatwake import stage as heatwake
 heatwake(g)
 # Wet masonry boils at the landing point. Each small plume has its own rise and decay.
 for j in range(12):
  ob=mesh('Extraction arc | wet contact vapor %02d'%j,'/Engine/BasicShapes/Plane',material=D+'/M_Arc_Vapor');ob.static_mesh_component.set_cast_shadow(False)
  def plume(t,j=j):
   f=t*24;born=DISCHARGE_FRAME+2+j*2.5;age=(f-born)/(22+j%4*3)
   _,hit=ends(min(max(t,born/24), (DISCHARGE_FRAME+71)/24));u0=max(0,min(1,age));fade=math.sin(math.pi*u0)
   xx=hit[0]+math.sin(j*3.1)*7+u0*(13+4*j%5);yy=hit[1]+math.cos(j*1.9)*13-u0*7;zz=hit[2]+3+u0*(19+3*(j%5))
   normal=V(-.63,-.76,.17) if f>=479 else V(.76,-.59,.11);rot=u.MathLibrary.make_rot_from_z(normal)
   scale=max(.00001,fade*(.15+.37*u0));return (xx,yy,zz,rot.roll,rot.pitch,rot.yaw,scale*(1+j%3*.13),scale*(1.2+j%3*.12),1)
  sample(ob,plume,2)
 def camera(lo,t,v):
  if lo==328:a,b,ta,tb=(144,285,71),(116,268,58),(0,98,4),(0,114,2)
  elif lo==389:a,b,ta,tb=(64,251,29),(49,241,19),(0,148,3),(0,159,0)
  elif lo==445:
   chase=ramp(t*24,444,477)
   return (-175+58*chase+11*v,966-17*v,396-11*v),(-453+175*chase+9*v,571+33*v,72+9*v)
  else:
   start,hit=ends(t);p=V(*hit)+V(-137+8*v,-138-11*v,44+4*v);target=V(*hit)*.83+V(*start)*.17;return p.to_tuple(),target.to_tuple()
  interp=lambda a,b:[x+(y-x)*v for x,y in zip(a,b)]
  return local(t,interp(a,b)).to_tuple(),local(t,interp(ta,tb)).to_tuple()
 return camera
