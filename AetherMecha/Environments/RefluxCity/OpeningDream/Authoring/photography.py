from math import sin,cos,pi,atan2,sqrt,degrees,radians
import json
from pathlib import Path
marks=json.loads((Path(__file__).resolve().parents[1]/'Source/Jay_landmarks.json').read_text())
def ease(x):x=max(0,min(1,x));return x*x*(3-2*x)
def mix(a,b,x):return tuple(i+(j-i)*x for i,j in zip(a,b))
def angle(p,t):
 x,y,z=(b-a for a,b in zip(p,t)); return degrees(atan2(z,(x*x+y*y)**.5)),degrees(atan2(y,x))
def dist(a,b):return sqrt(sum((i-j)**2 for i,j in zip(a,b)))
locked=json.loads((Path(__file__).resolve().parents[1]/'Source/Jay_original_camera_marks.json').read_text())
def eyes(t,marks=marks):
 t=min(t,75.)
 def v(i):return mix(marks[str(i)]['J_Adj_L_FaceEye'],marks[str(i)]['J_Adj_R_FaceEye'],.5)
 return mix(v(int(t)),v(min(75,int(t)+1)),t%1)
shots=[(0,7.25,'01 | Borrowed light'),(12.25,21,'02 | A familiar current'),(21,29.,'03 | Over the edge'),(40.25,45,'04 | Beneath the veil'),(45,49.,'05 | Along platform four'),(53.5,60,'06 | Recognition'),(60,74,'07 | The sleeping city'),(74,77,'08 | Something beyond the trains'),(77,81,'09 | Her returning gaze'),(81,83,'11 | Sixth alarm'),(50.25,51.75,'05b | The eastern rock arch'),(7.25,12.25,'01b | Light crossing the knuckles'),(51.75,53.5,'05c | At the controls'),(49.,49.+14./24.,'05a | Traction pedals'),(49.+14./24.,50.25,'05a2 | The tread reaches its stop')]
shots.extend([(31.625,32.875,'03a | The canopy ram'),(32.875,34.50,'03b | Canopy seal'),(34.50,37.125,'03c | Weight on the wet landing'),(37.125,40.25,'03d | The lantern sweep')])
shots.append((29.,31.625,'03 | At the controls'))
forest_marks=json.loads((Path(__file__).resolve().parents[1]/'Source/Lhaeira_camera_marks.json').read_text())
def lens(i,t):
 a,b,_=shots[i];q=ease((t-a)/(b-a));eye=eyes(t)
 if i in (19,15,16,17,18):
  base=(-5480.,9300.,-2902.)
  if i==19:
   # See the seated operator and both grips through the open frame as the pilot looks down.
   p=mix((105,-338,260),(70,-300,254),q);aim=mix((4,-33,259),(8,-37,255),q)
   mm,ap=35.,4.;focus=dist(p,(0,-25,278))
  elif i==15:
   # Three-quarter profile. The open rim silhouettes against the service gallery, then crosses the pilot.
   p=mix((193,-340,260),(161,-330,278),q);aim=mix((12,-47,301),(7,-57,285),q)
   mm,ap=32.,4.;focus=dist(p,(45,-56,302))
  elif i==16:
   p=mix((-117,-288,270),(-57,-262,278),q);aim=mix((0,-47,261),(0,-32,270),q)
   mm,ap=41.,3.2
   pane=dist(p,(0,-76,254));visor=dist(p,(0,-33,280))
   focus=pane+(visor-pane)*ease((t-33.24)/.84)
  elif i==17:
   # Truck across the knee linkage while keeping the sole and its contact shadow in the frame.
   p=mix((-304,-225,74),(-301,-235,76),q);aim=mix((-14,-36,88),(-27,-89,74),q)
   mm,ap=27.,5.6;focus=dist(p,aim)
  else:
   # Look over the rear quarter and leave the forward landing open for the two pools of light.
   p=mix((54,266,572),(84,255,606),q);aim=mix((2,-218,163),(40,-239,160),q)
   mm,ap=18.3-.4*q,6.3;focus=dist(p,aim)
  return tuple(v+w for v,w in zip(p,base)),angle(p,aim),mm,focus,ap
 if i==0:
  p=mix((-31,149,29),(-21,139,26),q);aim=(eye[0]+1,eye[1]-2,eye[2]-3.4);mm=51;fstop=3.2
 elif i==11:
  p=mix((-38,108,29),(-34,105,28),q)
  k=min(74,int(t));knuckle=mix(marks[str(k)]['J_Bip_L_Middle1'],marks[str(k+1)]['J_Bip_L_Middle1'],t%1)
  aim=(knuckle[0]-1.8,knuckle[1]+1.35,knuckle[2]-.2)
  return p,angle(p,aim),48.,dist(p,aim),6.3
 elif i==1:
  p=mix((20,142,32),(46,151,38),q);aim=(eye[0]+1.5,eye[1]-2.5,eye[2]-2.5);mm=59-8*q;fstop=4.5
 elif i==2:
  from transit import lower_shuttle_x
  advance=ease((t-21.)/8.6);tip=ease((t-23.45)/7.75)
  p=mix((-60.,-21.,49.),(-56.,176.,20.),advance)
  hand=(-17.,71.,12.);tram=(lower_shuttle_x(t)+165.,2250.,-6005.)
  near=angle((-60.,-21.,49.),hand);far=angle(p,tram)
  rack=ease((t-24.0)/5.35)
  focus=105.*(dist(p,tram)/105.)**rack
  return p,mix(near,far,tip),37.+24.*ease((t-26.)/5.6),focus,9.
 elif i==3:
  drift=ease((t-33.)/11.8)
  p=mix((321.,378.,-203.),(681.,471.,-173.),drift)
  opening=ease((t-37.8)/5.85)
  look=mix((-19.5,113.),angle(p,(250.,5420.,-4130.)),opening)
  pull=ease((t-34.)/5.2)
  return p,look,44.+8.*opening,1400.+4650.*pull,9.
 elif i==4:
  from transit import kiln_local_x
  p=mix((1460.,4678.,-4297.),(1288.,4702.,-4304.),q)
  passenger=(700.,5358.,-4320.)
  door=(kiln_local_x(t)+1100.,5575.,-4320.)
  aim=mix((410.,5505.,-4330.),(448.,5548.,-4327.),q)
  pull=ease((t-46.10)/2.70)
  focus=1./((1-pull)/dist(p,passenger)+pull/dist(p,door))
  return p,angle(p,aim),45.+2.*q,focus,1.8
 elif i==5:
  p=mix((-59,142,31),(-57,134,30.8),q);aim=(eye[0]+1.5,eye[1]+.5,eye[2]-1.1);mm=65;fstop=4.8
 elif i==6:
  settle=ease((t-60)/6.3)
  p=mix((-3350,-4850,270),(-2600,-8060,1020),settle)
  aim=mix((80,14900,-3460),(0,15200,-3170),settle)
  return p,angle(p,aim),25.2-2.4*settle,21200.,12.
 elif i==10:
  from transit import kiln_local_x
  p=mix((2485.,5790.,-4288.),(2494.,5795.,-4289.),q)
  aim=(kiln_local_x(t)+1530.,5635.,-4320.)
  return p,angle(p,aim),43.+2.*q,dist(p,aim),2.2
 elif i==12:
  from transit import kiln_local_x
  nose=kiln_local_x(t)+1617.
  p=mix((nose+510.,5390.,-4160.),(nose+433.,5419.,-4170.),q)
  aim=(nose-22.,5650.,-4320.+2.*q)
  # Work forward of the driver. The flange and moving reflections carry focus.
  dome=(nose+62.,5619.,-4305.)
  return p,angle(p,aim),30.+2.*q,dist(p,dome)*.87,1.5
 elif i==13:
  from transit import kiln_local_x
  nose=kiln_local_x(t)+1617.
  from traction import cab_vibration
  vibration=cab_vibration(t)
  p=mix((nose-116.,5576.,-4395.7),(nose-111.5,5578.,-4396.),q)
  aim=(nose-83.,5629.,-4401.+vibration)
  return p,angle(p,aim),35.,dist(p,aim),5.0
 elif i==14:
  from transit import kiln_local_x
  nose=kiln_local_x(t)+1617.
  p=mix((nose-49.,5573.,-4383.5),(nose-51.,5574.,-4385.),q)
  aim=(nose-69.,5629.,-4400.-2.4*q)
  return p,angle(p,aim),38.,dist(p,aim),5.0
 elif i==7:
  p=mix((-56,147,36),(-53,143,35),q)
  aim=(eye[0]+1.7,eye[1],eye[2]-2.0);mm=62;fstop=4.5
 elif i==8:
  sample=max(0.,min((t-77.)*24.,len(forest_marks)-1.001));k=int(sample)
  row=mix(forest_marks[k],forest_marks[k+1],sample-k)
  def in_forest(v):return (v[0],v[1]-90000.,v[2])
  p=in_forest(row[:3]);aim=in_forest(row[3:6]);near_eye=in_forest(row[6:])
  pitch,yaw=angle(p,aim)
  # Swing the lens around its entrance pupil. Her gaze continues to meet the viewer.
  settle=ease((t-79.43)/1.44)
  return p,(pitch+1.192*settle,yaw+1.662*settle),72.,dist(p,near_eye),3.8
 else:
  # The alarm is a calibrated full-screen optical plate.
  p=(-224.,-89680.,153.);aim=(1.,-90006.,142.)
  return p,angle(p,aim),72.,dist(p,aim),3.4
 return p,angle(p,aim),mm,dist(p,eye if i in [0,1,5] else aim),fstop

