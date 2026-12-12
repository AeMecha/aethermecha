from geography import *
palms=json.loads((ROOT/"Source/sculling_palm.json").read_text())
def camera(name,f,take):
 a,b=take;t=f/24;s=max(0.,min(1.,(f-a)/(b-a)));s=s*s*(3-2*s)
 x,y,z,yaw,roll,pitch=body(f)
 F=(-sin(radians(yaw)),cos(radians(yaw)))
 R=(F[1],-F[0])
 def at(l,fw,h):return (x+l*R[0]+fw*F[0],y+l*R[1]+fw*F[1],z+h)
 # lateral offset, forward offset, lens height, target offsets & focus; cm and mm
 if name.startswith('glade'):
  # Reuse the donor glade's camera paths in its own coordinate frame.
  az,endaz,r0,r1,z0,z1,eye,lens,offset={
   'gladeopen':(-25,3,545,395,87,141,82,35,12),'gladedance':(18,-5,402,308,146,144,113,46,-7),
   'gladeturn':(24,-2,425,358,78,159,97,39,5),'gladehands':(19,4,225,188,147,153,135,51,-5)}[name]
  ang=radians(az+(endaz-az)*s);rad=r0+(r1-r0)*s
  pos=(x+sin(ang)*rad,y+cos(ang)*rad,z+z0+(z1-z0)*s)
  aim=(x-71+80*s,y+52*(1-s),z+72+22*s) if name=='gladeopen' else (x+offset+2*sin(math.pi*s),y,z+eye+2*sin(math.pi*s))
  return pos,aim,lens,5.6
 if name=='shorematch':return at(-15+28*s,212-23*s,123+15*s),at(1,0,125),35,4.8
 if name=='surfbridge':
  # Let a wash of phosphorescence carry the shoreline into the back-float.
  # The camera is above the wrack line with the incoming water in front of it.
  yy=-105.-32.*s;xx=strand(yy)
  return (xx+91.-12.*s,yy-86.+7.*s,104.+29.*s),(xx-52.-31.*s,yy+65.,3.),36,8
 if name in ('front','profile','threequarter','full','face','feet','longshore'):
  specs={
   'front':(-31+18*s,197-19*s,147+5*s,4,0,133,52),
   'profile':(195-20*s,63+28*s,143-5*s,-4,0,139,50),
   'threequarter':(-130-22*s,160-27*s,99+18*s,3,0,127,36),
   'full':(-323+15*s,265-52*s,107+15*s,-5,3,84,34),
   'face':(-23+18*s,130-8*s,145,0,0,143,61),
   'feet':(-134-8*s,52-30*s,32+5*s,0,4,16,34),
   'longshore':(-510+52*s,330+60*s,168-40*s,30,-15,86,29)}
  if name=='threequarter' and a>mark(94):
   # On the reprise put more water ahead of her gaze, opening the frame before the aerial.
   return at(154+18*s,168-9*s,109+19*s),at(6,6,126+2*s),40,5.6
  side,forward,h,ls,fs,hs,lens=specs[name]
  return at(side,forward,h),at(ls,fs,hs),lens,5.6
 if name=='treewater':return at(280-94*s,560-90*s,247-76*s),at(-50,-75,93),24,8
 if name=='shelllife':
  xx,yy=strand(-135)-38,-135
  return (xx+28-8*s,yy+62-6*s,29-3*s),(xx,yy+2,3.25),46,12.0
 if name=='plants':return at(-88,266,35+13*s),at(-318,-93-53*s,38),31,7.1
 if name=='birds':return at(-80+55*s,35+43*s,665-112*s),at(-28,15,6),27,6.3
 if name.startswith('water'):
  # Negative forward distance follows the reclined torso toward her head.
  if name=='watertouch':
   wrist,pad,tip=palms[min(len(palms)-1,max(0,f-FLOAT))]
   palm=[.30*a+.70*b for a,b in zip(wrist,pad)]
   offset=68+9*(1-s)
   # Look across the drifting fingers, keeping a little wrist and ocean in frame.
   eye=(palm[0]+offset*R[0]-29*F[0],palm[1]+offset*R[1]-29*F[1],palm[2]+30+9*s)
   target=(palm[0]+3*R[0],palm[1]+3*R[1],palm[2])
   return eye,target,46,5.0
  if name=='waterface' and a>mark(178):
   # Approach along the same side of the axis, lower the lens to the swell
   # and hold the near eye in focus on the second portrait.
   return at(-108+13*s,-155+6*s,79+5*s),at(-2,-141,14),53,4.8
  if name=='waterface':return at(-67+14*s,-167+16*s,100+8*s),at(0,-140,12),49,5.6
  if name=='waterlow':return at(-169+24*s,-243+27*s,64+14*s),at(-1,-90,12),41,7.1
  if name=='waterfull':return at(-133+21*s,-164+7*s,258-11*s),at(0,-79,3),34,7.1
  if name=='watertop':
   # At a true zenith a look-at camera can roll half a turn in a single step.
   # Stay on a shallow 12-degree arc with an unambiguous horizontal bearing.
   a=radians(150+12*s)
   return at(-7+62*cos(a),-82+62*sin(a),417+20*s),at(-7,-82,0),32,8
  return at(-256+28*s,-235+29*s,252-22*s),at(-4,-83,10),32,7
 if name=='floodwide':
  # Keep Lhaeira and the land's edge in frame; the flooded decks sit off her shoulder.
  return (x+445-36*s,y-92+18*s,z+115+3*s),(x-530,y-178,z+124+3*s),34,9
 if name=='offshoreshelf':
  # The storm answers the vocal before we cut back to her on the bluff.
  return (x-42-76*s,y-323+35*s,z+149+12*s),(x-2300,y-642+54*s,z+537+22*s),33,9
 if name in ('cliffwide','archwide','cliffside','cliffface'):
  if name=='cliffface':return at(-58+28*s,152-15*s,146),at(-2,0,140),54,6.3
  if name=='archwide':return (-302-26*s,5465-65*s,393+15*s),(-293,3110,340+4*s),28,9
  if name=='cliffside':
   # A low, full-length profile leaves air above the palm and rock beneath both soles.
   return at(-505+41*s,145+14*s,65+6*s),at(0,9,99+2*s),32,7.1
  return (x+548-80*s,y-110+39*s,z+152+7*s),(x-280,y+46,z+146+20*s),28,8
 if name=='returnface':return at(-53+23*s,179-21*s,143),at(-2,0,137),52,5.6
 if name=='returnwide':return at(90-30*s,-380,89+16*s),at(-20,0,120),28,8
 if name=='moonwalk':return (x-525+32*s,y-310,z+104),(x+160,y+96,z+183+14*s),23,9
 if name=='meadowwide':
  return (x-477+46*s,y-333+24*s,z+149+36*s),(x+268,y+155,z+229+30*s),24,8
 if name=='moonsky':
  # The closing composition holds her planted silhouette and the flowers in
  # the lower third while the moon and its halo remain inside the top edge.
  return (x-630-34*s,y-318-17*s,z+184+14*s),(x+620,y+380,z+365+20*s),18,9
 raise KeyError(name)
