# Distinct camera positions in the existing hall. All tertiary moves stay on the same side of the podium.
cuts=seq.add_track(u.MovieSceneCameraCutTrack)
angles={
 'host':((5415,64,365),(5470,77,366),(5584,115,349),(5582,117,351),58),
 'close':((5464,139,365),(5494,135,364),(5582,117,355),(5583,116,356),63),
 'laugh':((5469,183,356),(5501,164,357),(5585,118,353),(5583,118,356),59),
 'sidehost':((5482,-4,353),(5472,24,358),(5585,116,348),(5585,113,352),52),
 'embers':(woodland(-36, 323, 82),woodland(-18, 302, 106),woodland(0, 0, 112),woodland(0, 0, 125),50),
 'fireveil':(woodland(-52, 320, 102),woodland(-15, 297, 117),woodland(1, 0, 128),woodland(1, 0, 136),53),
 'firewide':(woodland(62, 348, 94),woodland(27, 316, 110),woodland(0, 0, 109),woodland(-1, 0, 116),47),
 'fireeyes':(woodland(25, 294, 119),woodland(7, 284, 132),woodland(1, 0, 124),woodland(0, 0, 123),78),
 'firecrane':(woodland(-48, 334, 157),woodland(-12, 304, 109),woodland(0, 0, 118),woodland(0, 0, 124),50),
 'projection':((4440,-419,275),(4535,-413,287),(4825,-616,260),(4825,-616,292),44),
 'bluegirl':((4241,254,264),(4380,302,244),(4825,616,245),(4825,616,284),44),
 'redgirl':((2802,684,307),(2836,672,305),(2993,623,279),(2994,621,282),51),
}
# Stage eyelines stay on Chuck. The title arrives in a three-quarter portrait with the turbine visible behind him.
angles.update({
 'mic portrait':((5419,172,344),(5451,164,352),(5581,116,352),(5581,114,354),55),
 'title portrait':((5390,204,353),(5381,191,363),(5596,99,345),(5602,89,348),51),
 'final words':((5435,70,360),(5454,78,359),(5584,115,349),(5584,115,351),61),
 'red return':((2780,710,251),(2819,696,271),(2994,617,264),(2995,616,278),48),
 'last dancer':((2840,557,295),(2854,565,301),(2995,616,264),(2996,616,274),51),
})
angles.update({
 'balcony sweep':((2700,-895,600),(3380,-912,624),(3800,110,144),(4160,110,125),21),
 'floor crane':((5145,485,425),(5148,-55,621),(3825,8,115),(3740,-45,146),21),
 'hall traverse':((3090,874,599),(3650,881,622),(4090,-100,120),(4280,-140,138),20),
 'overhead drift':((3310,-175,978),(3910,83,1006),(3690,27,30),(4170,12,28),20),
 'jayeyes':((2901,591,176),(2884,598,171),(2796,608,161),(2796,610,162),60),
})
exec(compile((Path(__file__).parent/'floor_coverage.py').read_text(),'floor_coverage.py','exec'))
angles['house speaker']=((5223,691,307),(5148,653,333),(5251,693,306),(5250,693,314),39)
rows=[(0,'house speaker'),(3.,'mic portrait'),(12.25,'host'),(14.75,'sidehost'),(18.70,'laugh'),(21.72,'mic portrait'),(30.3,'close'),(37.6,'host'),(42.12,'title portrait'),(50.1,'sidehost'),(54.3,'final words'),(voice_out/24,'opening duet')]
score=[(9.15,'opening reply'),(14.3,'turning hands'),(20.5,'balcony sweep'),(37.9,'embers'),(41.9,'paired sway'),(46.75,'hands rise'),(53,'side step'),(59.4,'profile'),(66.3,'left bank'),(72.89,'kick answer'),(78,'floor crane'),(97,'hands rise'),(102.9,'firewide'),(108,'backlight'),(114,'hall traverse'),(128,'paired sway'),(137.2,'sway reply'),(144,'wide partners'),(152,'left bank'),(157.8,'fireveil'),(163,'shoulder turn'),(169,'side step'),(176,'projection'),(180.58,'second kick'),(186,'overhead drift'),(202,'fireeyes'),(206,'kick answer'),(212,'violet duet'),(216.7,'firecrane'),(219.6,'backlight'),(221,'bluegirl')]
for i,(t,n) in enumerate(score):
 frame=song+round(t*24)
 if t>=46:
  near=min(tl['kicks'],key=lambda v:abs(frame-v[0]))[0]
  if abs(frame-near)<=7:frame=near
 rows.append((frame/24,n))
rows.extend([((peak-13)/24,'red return'),((peak+50)/24,'redgirl'),(6997/24,'jayeyes'),(7064/24,'last dancer')])
rows=sorted((round(t*24),n) for t,n in rows)
# Two ankle inserts disappear. In the later passage stay with the technician through his full take.
rows=[(f,'service desk' if f==setup_in else n) for f,n in rows if not trace_in<=f<trace_out]
rows=sorted(rows+[(trace_in,'signal fault'),(line_in+171,'follow the bus'),(line_in+289,'packet detail'),(line_in+442,'outside the network')])
angles.update({
 'service desk':((2820,551,193),(2828,558,188),(2797,631,144),(2799,632,145),34),
 'signal fault':((2781,684,152),(2784,678,153),(2785,611,156),(2786,611,158),42),
 'follow the bus':((2798,555,188),(2804,563,182),(2815,643,149),(2823,648,151),45),
 'packet detail':((2813.8,578.4,162.1),(2817.5,583.1,159.0),(2830,652.8,155),(2830,652.8,155),47),
 'outside the network':((2803,654,151),(2803,651,153),(2786,611,160),(2786,611,161),37),
})
rows=[(fault.CONSOLE_CUT if f==setup_in else f,
       {fault.FIRST_LOOK:'projector restart',fault.SECOND_LOOK:'losing registration'}.get(f,n)) for f,n in rows]
rows=sorted(rows+[(fault.HANDS_CUT,'hand on the bus')])
angles.update({
 'projector restart':((2686,459,165),(2699,474,166),(2830,602,195),(2850,610,204),26),
 'losing registration':((3178,502,260),(3166,492,265),(2984,591,268),(2983,595,273),30),
 'hand on the bus':((2724,692,148),(2732,687,155),(2793,625,139),(2790,613,157),38),
})
approved_cameras=json.loads((S/'ApprovedBookends/club_cameras.json').read_text())
recognition=json.loads((S/'recognition_camera.json').read_text());visits={};stats=[]
for i,(start,n) in enumerate(rows):
 stop=rows[i+1][0] if i+1<len(rows) else end
 if n in ('embers','firewide','fireveil','fireeyes','firecrane'):
  grade_keys.update({start-1:.97,start:0.,stop-1:0.,stop:.97})
 ca,cb,ta,tb,mm=angles[n];visit=visits.get(n,0);visits[n]=visit+1
 # Reprises reveal the other end of the same camera move, with a change of height and focal length.
 if n in ('projector restart','losing registration'):
  replaced={'projector restart':'hands rise','losing registration':'left bank'}[n]
  visits[replaced]=visits.get(replaced,0)+1
 if visit%2:ca,cb=cb,ca;ta,tb=tb,ta
 z=visit*2.3 if n in ('host','close','sidehost') else 6.5*visit
 if visit:mm=mm*(1.+.028*min(visit,3))
 cam=spawn(u.CineCameraActor,'%02d | %s'%(i+1,n),(ca[0],ca[1],ca[2]+z),folder='Cameras');c=cam.get_cine_camera_component()
 approved=approved_cameras.get(str(start)) if n not in ('opening duet','paired sway','opening reply','sway reply','hands rise','kick answer','second kick','house speaker','projector restart','losing registration','hand on the bus') else None;mm=approved['lens'] if approved else mm
 film=c.filmback;film.sensor_width=36.;film.sensor_height=20.25;c.filmback=film;c.current_focal_length=mm;c.current_aperture=3.9 if mm>=50 else 5.6
 if n in ('firewide','embers','fireveil','fireeyes','firecrane'):
  c.current_aperture=4.8
  look=c.get_editor_property('post_process_settings')
  for field,val in [('auto_exposure_bias',-.85),('color_gain',u.Vector4(.84,.58,.51,1.)),('color_contrast',u.Vector4(1.14,1.14,1.17,1)),('bloom_intensity',.63),('bloom_threshold',.58),('motion_blur_amount',.08)]:
   look.set_editor_property('override_'+field,True);look.set_editor_property(field,val)
  c.set_editor_property('post_process_settings',look);c.set_editor_property('post_process_blend_weight',1.)
 if n in ('follow the bus','packet detail','service desk'):c.current_aperture=8.
 if n=='projector restart':c.current_aperture=6.3
 if n=='hand on the bus':c.current_aperture=2.8
 if approved:c.current_aperture=approved['aperture']
 if n=='house speaker':c.current_aperture=8.
 if n in ('kick answer','floor crane','overhead drift','hands rise','hall traverse'):
  # One optical push on the phrase attack and a measured recovery, without shaking portraits.
  hero_hits=[f for f,v in tl['kicks'] if start<=f<stop-20 and v>=.55]
  selected=[]
  for f in hero_hits:
   if not selected or f-selected[-1]>=103:selected.append(f)
  vals={start:mm,stop-1:mm}
  for hit in selected:
   for df,amount in [(-5,0),(0,.034),(4,.055),(10,.031),(21,0.)]:
    if start<=hit+df<stop:vals[hit+df]=mm*(1.+amount)
  float_track(c,'CurrentFocalLength','CurrentFocalLength',vals,cam)
 fs=c.focus_settings;fs.focus_method=u.CameraFocusMethod.MANUAL;c.focus_settings=fs;b=bind(cam);ch=sec(b.add_track(u.MovieScene3DTransformTrack),start,stop).get_all_channels()
 for channel in ch[6:]:channel.set_default(1.)
 shot=sec(cuts,start,stop);shot.set_camera_binding_id(seq.get_binding_id(b))
 foc={};prev=None
 for f in sorted({start,stop-1,*range(start,stop,5)}):
  x=(f-start)/max(1,stop-1-start);k=x*x*(3-2*x);q=V(*[v+(w-v)*k for v,w in zip(ca,cb)]);q.z+=z+.8*math.sin(math.pi*x)
  at=V(*[v+(w-v)*k for v,w in zip(ta,tb)])
  if n in ('embers','firewide','fireveil','fireeyes','firecrane'):
   # Arc about the hearth; lateral parallax separates the smoke from the dancer.
   q.x+=12*math.sin(math.pi*x)*(1 if n=='firewide' else -1)
   q.z+=7*math.sin(math.pi*x)*(1 if n=='fireveil' else -.55)
  if n in ('balcony sweep','floor crane','hall traverse','overhead drift'):
   # A small arc maintains foreground parallax on the long rail moves.
   bow=math.sin(math.pi*x)**2
   vx,vy=cb[0]-ca[0],cb[1]-ca[1];span=math.hypot(vx,vy)
   q.x-=vy/span*49.*bow;q.y+=vx/span*49.*bow;q.z+=18.*bow
  rot=u.MathLibrary.find_look_at_rotation(q,at);yaw=rot.yaw if prev is None else prev+math.remainder(rot.yaw-prev,360);prev=yaw
  if n=='jayeyes':
   # Use the approved reaction take's original optical axis at every sampled frame.
   old=recognition['channels']
   i=next(i for i,p in enumerate(old[0]) if p[0]==f)
   rot=R(roll=old[3][i][1],pitch=old[4][i][1],yaw=old[5][i][1]);yaw=rot.yaw
   q=V(*[old[k][i][1] for k in range(3)])
  if approved:
   keys=approved['xyzr'];v=[ch[str(f)] for ch in keys]
   q=V(*v[:3]);rot=R(roll=v[3],pitch=v[4],yaw=v[5]);yaw=v[5]
  if f==start:cam.set_actor_location_and_rotation(q,rot,False,True)
  for channel,val in zip(ch,[q.x,q.y,q.z,0.,rot.pitch,yaw]):key(channel,f,val)
  focus=(q-at).length()
  if n=='hand on the bus':
   near=(q-V(2793,630,130)).length();far=(q-V(2788,609,160)).length()
   rack=max(0.,min(1.,(x-.30)/.48));focus=near+(far-near)*rack*rack*(3.-2.*rack)
  if n=='fireeyes':
   ember_focus=(q-V(*woodland(0,170,111))).length()
   rack=max(0,min(1,(x-.09)/.61));rack=rack*rack*(3-2*rack);focus=ember_focus+(focus-ember_focus)*rack
  foc[f]=approved['focus'][str(f)] if approved else focus
 float_track(c,'ManualFocusDistance','FocusSettings.ManualFocusDistance',foc,cam);stats.append([start,stop,n])
(S/'camera_edit.json').write_text(json.dumps(stats))

# Keep the technician in the same red wash as the crowd; the terminal stays emissive.
for first,last in ((setup_in,setup_out),(trace_in,trace_out)):
 grade_keys.update({first-1:.97,first:.95,last-1:.95,last:.97})
grade_keys.update({peak+7:.89,off-1:.89,off:0.})
