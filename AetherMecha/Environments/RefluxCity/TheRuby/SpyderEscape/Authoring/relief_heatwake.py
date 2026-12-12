"""Refraction travels with the live impact; detached updrafts rise from three strike sites."""
import unreal as u
from relief_cues import DISCHARGE_FRAME,ramp
from relief_traffic import BURN,sweep

def stage(g):
 mesh,sample,visible,D=(g[k] for k in ('mesh','sample','visible','D'))
 def wave(label,born,end,strength,seed,tracking):
  ob=mesh('Plasma distortion | '+label,'/Engine/BasicShapes/Plane',material=D+'/M_Rail_ImpactAir')
  comp=ob.static_mesh_component;comp.set_cast_shadow(False)
  for i,value in enumerate((born/24,seed,strength,(end-born)/24)):
   comp.set_default_custom_primitive_data_float(i,value)
  def position(t):
   f=t*24;k=ramp(f,born,end)
   if tracking:x,y,z=sweep(min(478,max(born,f))/24)
   else:x,y,z=sweep(born/24)
   # The sheet is between the strike and the lens. Lights, limbs and rail joints
   # behind it supply continuous features the viewer can see bend through the air.
   center=u.Vector(x+(12+32*k if tracking else 21+37*k),y+53, (z+7*k if tracking else 42+81*k))
   camera=u.Vector(-175+58*ramp(f,444,477),958,390);normal=camera-center
   right=u.Vector(-normal.y,normal.x,0);rot=u.MathLibrary.make_rot_from_xz(right,normal)
   growth=ramp(f,born,born+9)
   width=(157+112*growth if tracking else 92+152*growth+41*k)
   height=(153+70*growth if tracking else 107+102*growth+63*k)
   return (*center.to_tuple(),rot.roll,rot.pitch,rot.yaw,width/100,height/100,1)
  b=sample(ob,position,1,born,end+1);visible(b,[(0,False),(born,True),(end,False)])
 wave('pressure at the moving impact',DISCHARGE_FRAME,482,.031,2.82,True)
 for j,born in enumerate(BURN.values()):
  wave('rising wake '+str(j),born,min(517,born+43+j*4),.017,1.38+2.11*j,False)

