"""Shoot-specific light, breath and pools of burning debris on the rail."""
import math
import random
import unreal as u
from relief_cues import N,TOTAL,ROTARY_IN,CHARGE_FRAME,ramp
from relief_traffic import sweep

def atmosphere_clock(g,keeper):
 seq,load,D=(g[k] for k in ('seq','load','D'))
 comp=keeper.skeletal_mesh_component
 index=comp.get_material_index('W9_Visor');assert index>=0
 comp.set_material(index,load(D+'/M_Rail_KeeperGlass'))
 for slot in ('Iris','Catchlight'):
  ix=comp.get_material_index('Ryder_'+slot);assert ix>=0
  comp.set_material(ix,load(D+'/MI_Rail_Keeper'+slot))
 track=seq.add_track(u.MovieSceneMaterialParameterCollectionTrack)
 track.set_editor_property('mpc',load(D+'/MPC_LockNineAtmosphere'))
 section=track.add_section();section.set_range(0,TOTAL)
 rate=seq.get_tick_resolution()
 def cue(name,f,value):
  tick=round(f*rate.numerator/(24*rate.denominator))
  section.add_scalar_parameter_key(name,u.FrameNumber(tick),value,u.MovieSceneKeyInterpolation.LINEAR)
 cue('FilmSeconds',0,0.);cue('FilmSeconds',TOTAL-1,(TOTAL-1)/24)
 for f in [0,234,*range(235,265),N-1]:
  bloom=ramp(f,236,246)*(1-ramp(f,246,262))
  cue('Exhale',f,bloom)

def sustained_flash(g,source):
 mesh,sample,D=(g[k] for k in ('mesh','sample','D'))
 ob=mesh('Rotary | hot gas between exposures','/Engine/BasicShapes/Plane',material=D+'/M_Rail_RotaryAfterglow')
 ob.static_mesh_component.set_cast_shadow(False)
 def pulse(t):
  f=round(t*24);origin,direction=source(t)
  # A single card contains the barrel axis and faces the photographed side of the plume.
  camera=u.Vector(224,1210,231);view=camera-origin
  normal=view-direction*sum(a*b for a,b in zip(view.to_tuple(),direction.to_tuple()))
  rotation=u.MathLibrary.make_rot_from_xz(direction,normal)
  strength=.72+.28*math.cos((f-ROTARY_IN)*2.71)
  length=51.+37.*strength;width=32.+22.*strength
  center=origin+direction*(length*.46)
  live=1. if ROTARY_IN<=f<CHARGE_FRAME else .00001
  return (*center.to_tuple(),rotation.roll,rotation.pitch,rotation.yaw,live*length/100,live*width/100,1)
 sample(ob,pulse,1,ROTARY_IN-1,CHARGE_FRAME+1)

def burning_rail(g):
 mesh,light,intensity,seq,visible,D=(g[k] for k in ('mesh','light','intensity','seq','visible','D'))
 rng=random.Random(1938)
 for j,at in enumerate((447,448,450,453,454,457,459,460,463,465,467,469,472,475)):
  x,y,_=sweep(at/24);x+=rng.uniform(-19,21);y+=rng.uniform(-32,53)
  w=rng.uniform(34,64);d=rng.uniform(17,34);h=rng.uniform(43,91)
  if j in (2,5,9):h*=1.28
  z=8 if x < -620 else 4.2;seed=rng.random()*7
  name='Burning rail | %02d '%j
  def layer(suffix,meshname,material,pos,scale):
   ob=mesh(name+suffix,'/Engine/BasicShapes/'+meshname,pos,material=D+'/M_Rail_'+material)
   ob.set_actor_scale3d(u.Vector(*scale));comp=ob.static_mesh_component;comp.set_cast_shadow(False)
   for k,value in enumerate((at/24,seed,w,d,h)):comp.set_default_custom_primitive_data_float(k,value)
   visible(seq.add_possessable(ob),[(0,False),(at,True)])
  layer('fire and smoke','Cube','FloodFire',(x,y,z+h),(w*.02,d*.02,h*.02))
  layer('glowing residue','Plane','FloodCoals',(x,y,z+.45+j*.033),(w*.022,d*.023,1))
  if j in (2,5,9,12):
   lamp=light(name+'spill',(x,y,z+39),(1,.235,.045),0,340)
   lamp.light_component.set_lighting_channels(True,True,False)
   power=rng.uniform(300,460)
   keys=[(0,0),(at,0),(at+3,power),(at+7,power*.66)]
   for f in range(at+10,N,4):
    amp=.54+.14*math.sin((f-at)*.46+seed)+.10*math.sin((f-at)*.73)
    keys.append((f,power*amp))
   intensity(lamp,keys)
