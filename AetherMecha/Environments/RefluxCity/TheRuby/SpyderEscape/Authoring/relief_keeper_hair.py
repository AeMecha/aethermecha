"""Combed, tapered locks follow the fitted grey crop and extend behind the ears."""
import math,random
from mathutils import Vector
def style(materials,piece):
 rng=random.Random(6439)
 tones=('Slate','Silver','Pewter')
 import bpy
 for tone in tones:materials[tone]=bpy.data.materials.new('W9_'+tone)
 for index,tone in enumerate(tones):
  points=[];faces=[]
  for j in range([365,175,290][index]):
   a=rng.uniform(-math.pi,math.pi);front=max(0,math.cos(a))
   start=rng.uniform(.16,1.51-.55*front)
   direction=(1 if a>=-.18 else -1)*rng.uniform(.18,.43)
   final_front=math.cos(a+direction)
   rear=max(0.,-final_front)
   end=1.64-.48*max(final_front,0.)+.66*rear+rng.uniform(-.10,.09)
   start=min(start,end-.29)
   width=rng.uniform(.0014,.0047)
   for k in range(15):
    t=k/14;ph=start+(end-start)*t;az=a+direction*math.sin(math.pi*t*.57)+.042*math.sin(2.7*t+a)
    length=(.045+.009*(index%2))*rear*t**2
    lift=.006+.010*math.sin(math.pi*t)+.007*t
    widen=width*(.07+.93*(1-t)**.52)*min(1,.21+t*7)
    outward=Vector((math.sin(az)*math.sin(ph),-math.cos(az)*math.sin(ph),math.cos(ph)))
    c=Vector((.105*math.sin(ph)*math.sin(az),-.004-.107*math.sin(ph)*math.cos(az),1.638+.13*math.cos(ph)-length))+outward*lift
    tan=Vector((math.cos(az),math.sin(az),0))
    n=len(points);points.extend((c-tan*widen,c+outward*widen*.49,c+tan*widen))
    if k:faces.extend([(n-3,n-2,n+1,n),(n-2,n-1,n+2,n+1)])
  piece('Brushed silver | '+tone,points,faces,'J_Bip_C_Head',tone,smooth=True)
