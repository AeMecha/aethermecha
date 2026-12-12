"""Each contacted stalker sheds its outer surface before its bones fail."""
from math import sin,cos,pi
import unreal as u
from relief_cues import N
def stage(g,root,i):
 spawn,mesh,seq,attach,mainxf,sample,load,light,intensity,key,D=[g[n] for n in ('spawn','mesh','seq','attach','mainxf','sample','load','light','intensity','key','D')]
 frame=g['strike_frames'][i]
 for layer in ('Hull','Bone','Embers','Dust'):
  obj=spawn(u.GeometryCacheActor,'Arc breakup | %02d '%i+layer);attach(obj,root)
  gc=load(D+'/GC_Arc_'+layer);co=obj.get_geometry_cache_component();co.set_geometry_cache(gc);co.set_cast_shadow(False)
  b=seq.add_possessable(obj);vis=b.add_track(u.MovieSceneVisibilityTrack).add_section();vis.set_range(0,N);flag=vis.get_all_channels()[0];flag.set_default(False)
  for f,v in [(0,False),(frame,True),(frame+58,False)]:flag.add_key(u.FrameNumber(f),v)
  tr=b.add_track(u.MovieSceneGeometryCacheTrack);s=tr.add_section();s.set_range(frame,frame+58);p=s.params;p.geometry_cache_asset=gc;s.params=p
 for j in range(10):
  hot=j<6
  ob=mesh('Arc contact | %02d '%i+('flame ' if hot else 'ash ')+str(j),'/Engine/BasicShapes/Plane',material=D+'/M_Rail_'+('Flame' if hot else 'Soot'));attach(ob,root);ob.static_mesh_component.set_cast_shadow(False)
  def drift(t,j=j,hot=hot):
   age=(t*24-frame-(j*1.43 if hot else 7+(j-6)*2.6))/(18+j%4*3 if hot else 34)
   k=min(1,max(0,age));a=2*pi*j*.381;size=max(.00001,sin(pi*k)**.8*(.61+.29*k if hot else .80+.46*k))
   return (19*cos(a)+k*(16+j*1.5),10+19*sin(a)+8*k,36+(j%3)*15+k*(46 if hot else 95),90,0,18+7*j,size,size*(1.27 if hot else .92),1)
  sample(ob,drift,1)
 l=light('Arc contact | light through ash '+str(i),(0,0,70),(1,.245,.025),0,286);attach(l,root);l.light_component.set_lighting_channels(True,True,False)
 intensity(l,[(0,0),(frame-1,0),(frame+2,240),(frame+9,174),(frame+15,82),(frame+26,0),(N-1,0)])
