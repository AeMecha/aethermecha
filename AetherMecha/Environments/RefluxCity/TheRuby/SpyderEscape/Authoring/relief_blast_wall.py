"""A second wave is still climbing the side walls and the shutter abutments when the reactor goes."""
import math,unreal as u
from relief_cues import BLAST,SHELTER,MECH
def stage(g,char):
 spawn,sample,seq,attach,visible,load,D,light,intensity=[g[k] for k in ('spawn','sample','seq','attach','visible','load','D','light','intensity')]
 # The climb cache is baked in right-wall coordinates, with the foreclaws pointing down.
 rows=[(1048,1212,496,0,.99,.84,6),(1048,1568,364,0,1.14,.78,16),(1048,1855,573,0,1.05,.88,2),(1048,2258,430,0,.91,.71,13),(-1048,1615,465,180,1.02,.80,8),(-1048,2166,572,180,.92,.93,4),(538,2761,533,90,1.13,.75,10),(-652,2761,484,90,.96,.69,12)]
 for j,(x,y,z,yaw,size,rate,phase) in enumerate(rows):
  end=BLAST+max(1,round(math.hypot(x-MECH[1][0],y-MECH[1][1])/79.))
  start=814
  def path(t):
   f=t*24;return (x,y,z-(f-start)*(108/24)*rate*size,0,0,yaw,size,size,size)
  root=spawn(u.TargetPoint,'Blast wall anchor %02d'%j);sample(root,path,1,start,end)
  for layer in ('Hide','Marrow','Alloy','Eyes','Feelers'):
   ob=spawn(u.GeometryCacheActor,'Wall at detonation %02d | '%j+layer);attach(ob,root);cp=ob.get_geometry_cache_component();gc=load(D+'/GC_RailClimb_'+layer);cp.set_geometry_cache(gc);cp.set_cast_shadow(False)
   b=seq.add_possessable(ob);visible(b,[(0,False),(start,True),(end,False)])
   s=b.add_track(u.MovieSceneGeometryCacheTrack).add_section();s.set_range(start,end);p=s.params;p.geometry_cache_asset=gc;p.play_rate=rate;res=seq.get_tick_resolution();p.first_loop_start_frame_offset=u.FrameNumber(round(phase*res.numerator/(24*res.denominator)));s.params=p
  zz=path((end-1)/24)[2];n=(-math.cos(math.radians(yaw)),-math.sin(math.radians(yaw)),0)
  anchor=spawn(u.TargetPoint,'Wall ash anchor %02d'%j,(x,y,zz))
  anchor.set_actor_rotation(u.MathLibrary.make_rot_from_yz(u.Vector(0,0,-1),u.Vector(*n)),False);anchor.set_actor_scale3d(u.Vector(size,size,size*.64));char('Wall pressure front %02d'%j,anchor,end,('Hull','Bone','Embers','Dust'))
  lamp=light('Grazing light | wall route '+str(j),(x+n[0]*173,y+n[1]*173+86,zz+154),(.34,.47,.55),0,660);lamp.light_component.set_lighting_channels(True,True,False)
  intensity(lamp,[(0,0),(start-1,0),(start,255),(868,255),(end,480),(end+3,98),(SHELTER,0)])
