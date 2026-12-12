"""Wet impacts at planted feet and on the disturbed stall-side grate."""
import unreal as u,math
from relief_cues import *
from runner_exchange_gait import exchange_leg
def spray(g):
 seq,load,spawn,mainxf,key,B,ride,rider=[g[k] for k in ('seq','load','spawn','mainxf','key','B','ride','rider')]
 asset=load(B+'/Set/GC_Runner_Impact')
 def shots(name,hits,size):
  for slot in range(3):
   ob=spawn(u.GeometryCacheActor,name+' '+str(slot));cp=ob.get_geometry_cache_component();cp.set_geometry_cache(asset);cp.set_cast_shadow(False);b,ch=mainxf(ob);track=b.add_track(u.MovieSceneGeometryCacheTrack)
   for c in ch[6:9]:c.set_default(.0001)
   for f,x,y in hits[slot::3]:
    end=min(f+18,N)
    if end<=f:continue
    s=track.add_section();s.set_range(f,end);args=s.params;args.geometry_cache_asset=asset;s.params=args
    for c,val in zip(ch,(x,y,4.1,0,0,(f*51)%360)):
     key(c,max(0,f-1),val);key(c,f,val);key(c,end-1,val)
    for c in ch[6:9]:
     key(c,max(0,f-1),.0001);key(c,f,size);key(c,end-1,size);key(c,end,.0001)
 for side in ['Port','Starboard']:
  hits=[]
  for f in range(1,149):
   if exchange_leg(f-1,side,145)['swing']>0 and exchange_leg(f,side,145)['swing']==0:
    x,y,*_=rider(f/24,'Foot',side);hits.append((f,x,y))
  shots('Runner displaced water | '+side,hits,.84)
 for i in [0,2,3,6,9,12]:
  hits=[]
  for f in range(35+i*3,N-14,12+i%4):
   from relief_traffic import BURN
   if i in g['strike_frames'] and f>=g['strike_frames'][i]:continue
   if i in PREDATORS and f>=IMPACTS[PREDATORS[i]]-24:continue
   if i in FEEDERS and f>=CASUALTIES[FEEDERS[i][0]]-12:continue
   x,y=g['routes'][f][i][:2];hits.append((f,x+(-32 if f%2 else 32),y+50))
  shots('A claw breaks the flood %02d'%i,hits,.38 if i else .54)


 for i,hit in CASUALTIES.items():
  impacts=[]
  for k in (6,20,28):
   x,y,_=citizen(i,(hit+k)/24);impacts.append((hit+k,x+(4 if k==6 else -7),y+7))
  shots('Evacuee %02d | water at contact'%i,impacts,.63)
 from relief_breach_stage import mark
 for i,hit in IMPACTS.items():
  impacts=[]
  for offset,limb in [(19,'heel'),(28,'hip'),(32,'shoulder')]:
   f=hit+offset;x,y,_=mark(i,limb,f/24);impacts.append((f,x,y))
  shots('Keeper %02d | armor hits the flood'%i,impacts,.99 if not i else 1.13)
