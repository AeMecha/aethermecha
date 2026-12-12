"""24 fps action and sound cues, in the exchange's local centimetres."""
import math
N=720  # Duration of the captured ensemble performances.
def shunt(frame):
 # Opposed shoulder throws, a recovery, then one failing attempt after the breach.
 keys=((700,0),(713,-.28),(720,-.38),(727,1),(733,.66),(741,.12),(747,-.85),(752,-.63),(761,0),(822,0),(829,.28),(836,-.23),(848,0))
 for (a,x),(b,y) in zip(keys,keys[1:]):
  if a<=frame<=b:return x+(y-x)*ramp(frame,a,b)
 return 0.
WARNING=700
BLAST=WARNING+7*24
SHELTER=902
REFUGE_EXIT=1080
TOTAL=1488
def ramp(t,a,b):
 v=min(1,max(0,(t-a)/(b-a)));return v*v*(3-2*v)
def travel(t,start):
 v=t-start
 if v<=0:return 0
 if v<.65:return v*v/.65*.5
 return v-.325
# Market cashier, dock workers and sleepers. Runner routes converge on the gate from both sides.
CIV=[('Inez',-692,-480,2.05,236),('Harlan',-760,-254,3.15,221),('Vale',-510,-72,3.02,248),('Ivo',440,-855,2.70,254),('Inez',523,77,4.14,227),('Vale',-582,190,4.58,243),('Harlan',382,413,4.27,213),('Ivo',635,-355,3.79,225),('Inez',620,434,16.0,240)]
CIV=[(n,x,y,st if i!=8 else 17.88,v*(1.20 if i!=8 else 1.22)) for i,(n,x,y,st,v) in enumerate(CIV)]
# Workers coming up from the left arcade, a shift at the inspection rail, and the shelter arrivals.
CIV.extend([('Shift',63,810,1.2,235)]+[('Shift',x,y,st,speed) for x,y,st,speed in [
 (-510,-795,1.22,265),(107,-690,1.61,283),(-329,-346,1.83,249),(635,-712,2.21,275),
 (428,-406,2.45,241),(-710,-892,1.88,302),(-172,-570,2.82,269),(740,-156,3.11,259),
 (-328,110,3.64,282),(23,-247,3.77,304),(256,209,4.33,268),(-642,486,4.70,245)]])
# Two evacuees lose their footing in different parts of the exchange.
CASUALTIES={16:107,14:363}
FEEDERS={2:(16,0,-1),5:(16,9,1),8:(14,0,1),11:(14,8,-1)}
CIV[7]=('Ivo',712,-696,1.49,273)
for i,x,y,st in [(3,578,-999,-.46),(10,431,-963,-.19),(13,778,-1146,-.61),(14,246,-1733,6.45),(16,-286,-646,2.53)]:
 n,_,_,_,v=CIV[i];CIV[i]=(n,x,y,st,v)
def rest_angle(i):return (58,-49,20,70,-54,17,30,-28,8)[i%9]
def citizen(i,t):
 if i==9:
  arrive=ramp(t,1.8,5.62);x=37+38*arrive;y=810+162*arrive
  d=travel(t,6.62)*249
  # She waits just inside the refuge for the keeper who helped her.
  y+=d if d<1794 else 1794+104*(1-math.exp(-(d-1794)/104))
  x-=123*ramp(d,10,1260)+34*ramp(d,0,81)*(1-ramp(d,155,435))
  return x,y,4
 n,x,y,st,speed=CIV[i]
 if i in CASUALTIES:
  hit=CASUALTIES[i]/24;d=travel(min(t,hit),st)*speed
  drift=1-math.exp(-max(0,t-hit)*4.4)
  return x+11*math.sin(d/175)+(-17 if i==16 else 22)*drift,y+d+44*drift,4
 d=travel(t,st)*speed;y+=d
 ex=(-1 if x<0 else 1)*(90+42*(i%4));k=ramp(y,20,1750)
 if i==8 and y>2910:y=2910+560*(1-math.exp(-(y-2910)/560))
 if i==1 and y>2800:
  y=2800+330*(1-math.exp(-(y-2800)/330));ex-=86*ramp(y,2800,3110)

 if i in (6,11,15,17,20) and y>2798:
  y=2798+(289+48*(i%4))*(1-math.exp(-(y-2798)/(289+48*(i%4))));ex+=(1 if i%2 else -1)*63*ramp(y,2798,3020)
 lane={11:57,19:79,20:108}.get(i,0)*ramp(y,582,904)*(1-ramp(y,1069,1410))
 return (x+(ex-x)*k+lane+4*math.sin(d/170+i)*min(d/120,1),y,8 if abs(x)>640 and y<20 else 4)
def approach(i,t):
 from relief_traffic import ground
 return ground(i,t)
MECH=[(-405,1190),(486,1640)]
TROOPS=[(-192,895,1),(118,979,-1),(-537,1015,1),(323,1210,-1),(52,1338,1),(-282,1470,-1)]
def retreat(i,t):return (110+17*i)*ramp(t,20.1+i*.51,24.4+i*.5)+(35+i*4)*ramp(t,26,29.4)
def soldier(i,t):
 if i in (0,1):t=min(t,IMPACTS[i]/24)
 x,y,_=TROOPS[i];x+=14*ramp(t,3.5,5.4)*(1-ramp(t,7.14,8.65)) if i==1 else 0
 return (x+14*math.sin(i)*ramp(t,20,26),y+retreat(i,t),5)
def fallen_position(i):
 x,y,z=soldier(i,(N-1)/24)
 return x,y+(219 if i==2 else 0),z
def fallen_contact(i):
 x,y,_=fallen_position(i)
 return BLAST+max(1,round(math.hypot(x-MECH[1][0],y-MECH[1][1])/79.))
LAST_COVER=tuple(range(517,562,4))
NEAR_COVER=tuple(range(519,562,5))
def rounds(i):
 starts=[[7.54,8.09,12.61],[7.91,12.83],[8.17,12.70],[7.83,12.92],[8.05,12.64],[7.69,12.54]][i]
 bursts={round(t*24)+k for j,t in enumerate(starts) for k in ([0,3,6,10] if (j+i)%2 else [0,3,7])}
 return sorted(bursts|({204} if i==2 else {297} if i==3 else set())|(set(LAST_COVER) if i==5 else set(NEAR_COVER) if i==1 else set()))
ROTARY_IN=298
CHARGE_FRAME=328
ROTARY=[*range(ROTARY_IN,CHARGE_FRAME,2),CHARGE_FRAME-1]
DISCHARGE_FRAME=445
IMPACTS={0:526,1:571}
PREDATORS={3:0,6:1}
LASER=[(DISCHARGE_FRAME/24,(DISCHARGE_FRAME+33)/24)]
ARC_TARGETS=[0]
SHOTS=[
(0,40,'Exchange 09 | the sound above her',39,(-450,-291,144),(-502,-342,152),(-729,-478,136),(-702,-444,148)),
(40,82,'The east wall is moving',26,(-430,-130,162),(-467,-168,182),(-985,-506,358),(-986,-350,290)),
(82,102,'The market empties',28,(74,140,193),(107,252,211),(0,-495,128),(-45,-371,115)),
(102,119,'Under the counter | a runner disappears',32,(0,0,0),(0,0,0),(0,0,0),(0,0,0)),
(119,140,'A lunch tin outlives the rush',42,(0,0,0),(0,0,0),(0,0,0),(0,0,0)),
(140,180,'The keeper takes her elbow',34,(-180,404,138),(-208,1021,143),(-556,230,128),(-357,797,128)),
(180,199,'The line lets the residents through',36,(346,638,80),(278,710,96),(-159,928,123),(-138,987,125)),
(199,206,'Report across a wall of faces',47,(-69,677,132),(-70,684,133),(118,976,141),(118,978,141)),
(206,235,'Two reports in the blackout',38,(5455,154,137),(5452,149,136),(5393,82,128),(5393,82,128)),
(235,264,'Keeper | the held breath',55,(5428,94,148),(5416,83,147),(5395,4,145),(5395,4,145)),
(264,274,'Reverse | something at his shoulder',44,(6361,116,163),(6314,93,158),(6290,10,152),(6304,18,156)),
(274,298,'Overrun | the keeper vanishes under the pack',34,(319,973,119),(306,985,119),(97,664,104),(84,654,107)),
(298,328,'Rotary light on the faceplate',41,(208,1170,228),(242,1265,235),(468,1645,270),(480,1664,251)),
(328,351,'Excitation | the scavenged forearm',35,(-18,626,138),(-48,730,154),(-390,1195,242),(-396,1223,238)),
(351,377,'The second crossing | swallowed in the dark',39,(0,0,0),(0,0,0),(0,0,0),(0,0,0)),
(377,427,'The water under the rail',30,(0,0,0),(0,0,0),(0,0,0),(0,0,0)),
(427,445,'Excitation | the throat comes alive',53,(-18,626,138),(-48,730,154),(-390,1195,242),(-396,1223,238)),
(485,517,'Unit One | the trapped charge',29,(0,0,0),(0,0,0),(0,0,0),(0,0,0)),
(445,485,'Plasma | a single sweep along the rail',29,(-18,626,138),(-48,730,154),(-390,1195,242),(-396,1223,238)),
(517,562,'The line | one place empty',36,(0,0,0),(0,0,0),(0,0,0),(0,0,0)),
(587,605,'Keeper | a shadow across his visor',54,(0,0,0),(0,0,0),(0,0,0),(0,0,0)),
(562,587,'Breach | the other side of the rail',29,(0,0,0),(0,0,0),(0,0,0),(0,0,0)),
(605,624,'The sound beneath the shoulder lamp',42,(0,0,0),(0,0,0),(0,0,0),(0,0,0)),
(624,656,'She reaches back through the last light',31,(150,2511,94),(137,2550,83),(-51,2784,103),(0,2785,82)),
(656,WARNING,'Refuge | the empty hand',38,(18,3023,151),(10,3037,151),(-46,3195,152),(-47,3195,153))]
# The warning, the breach light and the transmitted impact each get their own perspective.
for lo,hi,label,lens in [
 (WARNING,763,'Unit Two | the pack closes on the marked cab',29),
 (763,805,'Unit Two | claw against the laminate',48),
 (805,826,'Unit Two | on the pilot side of the glass',25),
 (826,880,'The exchange | last light from Unit Two',27),
 (880,SHELTER,'Across the grating | the front overtakes the line',43),
 (SHELTER,940,'Refuge | one ripple at her boots',37),
 (940,REFUGE_EXIT,'Refuge | the pressure reaches the shutter',28),
 (REFUGE_EXIT,1140,'Refuge | the last runner stops',31),
 (1140,1180,'Service exit | a small hesitation',48),
 (1180,1258,'Refuge | down to her eyeline',38),
 (1258,1308,'Service exit | the offered hand',46),
 (1308,1384,'Service exit | two across the sill',33),
 (1384,TOTAL,'Next bay | one step too far',36)]:
 SHOTS.append((lo,hi,label,lens,*[(0,0,0)]*4))
SHOTS.sort(key=lambda shot:shot[0])
REVERSE_REPORTS=(209,212,216,225,229,232)
WATER_REPORTS=(382,385,390,405,411,423)
