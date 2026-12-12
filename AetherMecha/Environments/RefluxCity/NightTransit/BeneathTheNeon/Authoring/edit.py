# Time in seconds; after the conversation, lock cuts to nearby percussion transients.
beats=json.loads((D/'score.json').read_text())['beats']
shots=[]
def shot(t,site,name,pos,end,look,lookend,lens=39,stop=4.0):
 if t>=59 and t<229:
  near=[b for b in beats if abs(t-b)<.32];t=min(near,key=lambda b:abs(b-t)) if near else t
 shots.append((round(t*24),site,name,pos,end,look,lookend,lens,stop))
def carriage(t,n,p,e,a,b,lens,stop=3):shot(t,'ride',n,p,e,a,b,lens,stop)
carriage(0,'01 Window / a thought he cannot shake',(111,15,228),(83,25,223),(-48,113,217),(-45,107,216),41)
carriage(6.32,'02 Across the aisle',(113,-14,226),(96,-5,225),(-42,50,214),(-43,46,215),38,3.6)
carriage(11.7,'03 Jay catches the news',(65,23,224),(56,29,222),(-42,84,215),(-43,85,215),49)
carriage(14.6,'04 Municipal feed',(258,-51,245),(300,-41,250),(431,-13,262),(431,-13,262),44,4)
carriage(16.45,'05 Commute / Ryder in profile',(24,102,221),(30,96,222),(-43,21,215),(-42,21,215),53)
carriage(20.05,'06 Two outages',(65,24,224),(58,28,221),(-43,83,214),(-43,85,215),52)
carriage(25.48,'07 Older than the records',(117,-13,228),(100,-7,224),(-42,43,215),(-41,47,215),39,3.6)
carriage(30.4,'08 He watches the crawl',(271,-60,249),(291,-56,250),(431,-13,262),(431,-13,262),41)
carriage(32.65,'09 Jay / but',(66,33,221),(60,34,222),(-43,84,215),(-42,85,215),49)
carriage(35.0,'10 Ryder / Sector Three',(55,89,224),(40,79,222),(-41,23,215),(-41,20,214),46)
carriage(41.65,'11 The relay / two friends',(111,-16,226),(100,-9,224),(-41,47,215),(-42,48,215),38,3.7)
carriage(46.35,'12 Beside the point / green return',(59,92,221),(46,84,222),(-41,21,214),(-42,21,216),49,3.1)
carriage(53.15,'13 A smile fades',(75,27,223),(88,25,224),(-42,87,215),(-45,114,215),44,3.0)
carriage(58.2,'14 Local out of the glass',(1782,-524,302),(2820,-3080,1020),(1430,2,204),(490,220,301),36,5.6)
carriage(66.7,'15 The inhabited fault',(1250,-3450,1390),(-2580,-5810,2460),(102,1720,261),(640,4000,412),30,6.3)
shot(75,'world','16 Upper and lower rail',(2710,-2010,853),(2440,-1780,639),(2660,2450,498),(3780,3100,574),37,5.6)
shot(80,'market','17 Broth at shift change',(-380,-368,151),(12,-331,154),(-81,85,165),(152,104,168),32)
shot(88,'club','18 Vesper after midnight',(-340,-340,147),(-145,-359,151),(-61,103,182),(102,113,198),32)
shot(94,'salvage','19 The coil merchants',(-161,-171,149),(47,-115,140),(-31,72,142),(48,74,117),40)
shot(100,'alley','20 Night intake',(-199,-168,160),(-150,-166,158),(13,62,135),(24,69,134),53)
shot(106,'forgotten','21 A better level',(-251,-322,125),(-162,-342,118),(-32,123,113),(-15,148,160),33)
shot(113,'industry','22 Shift under load',(-430,-406,56),(-210,-337,72),(85,170,235),(159,189,252),32)
shot(121,'family','23 The tin runner',(-162,-161,60),(22,-153,61),(-49,50,72),(54,51,78),34)
shot(128.5,'gate','24 Ordinary detour',(-385,-306,160),(-118,-286,158),(-89,120,180),(114,142,174),37)
shot(134,'notices','25 Someone is still looking',(-227,-163,169),(82,-155,161),(-117,224,174),(106,225,169),43)
shot(139,'dark','26 Beyond the seal',(-192,-60,143),(-125,183,139),(0,1440,172),(12,1720,162),29,4.5)
shot(145.5,'family','27 Canteen windows',(-265,-250,155),(-197,-201,148),(-45,74,133),(-28,76,126),39)
shot(150,'platform','28 Last local / Cinder Row',(-584,-1360,407),(-425,-1020,321),(130,-191,167),(187,-155,155),35,5.6)
shot(155,'platform','29 Walking home',(545,-472,165),(993,-469,168),(407,-214,140),(894,-210,145),44)
shot(160,'bridge','30 The suspended stair',(636,1390,693),(515,821,434),(0,720,118),(0,312,94),38,5.6)
shot(166,'bridge','31 Side by side',(102,-13,171),(113,-449,163),(0,220,149),(0,-289,153),43)
shot(171,'loft','32 Home / reclaimed fittings',(-520,-345,186),(-321,-305,160),(-51,81,129),(35,162,144),32)
shot(176,'loft','33 Two workbenches',(413,-135,149),(259,-128,146),(165,102,112),(-19,169,120),35)
shot(180.0,'bay','34 The hoist wakes',(-316,-226,55),(-248,-178,84),(-413,128,55),(-423,120,86),40)
shot(184.0,'bay','35 Survey hydraulic',(-198,-142,112),(-202,-147,224),(-402,138,99),(-407,136,299),43)
shot(188.0,'bay','36 In the breech of the survey cab',(519,-166,221),(485,-133,265),(392,108,297),(398,112,321),49)
shot(191.5,'bay','37 Their two machines',(-162,-678,104),(12,-719,137),(-5,155,247),(0,158,243),25,6.3)
shot(195.4,'bay','38 Ryder / revised load linkage',(-665,-190,203),(-605,-149,157),(-511,138,253),(-518,122,201),42)
shot(201.0,'bay','39 Jay takes his measure',(30,-239,169),(59,-225,160),(96,-49,147),(119,-56,150),42)
shot(204.0,'bay','40 Automated return to zero',(455,-179,174),(495,-176,283),(392,82,252),(395,102,353),39)
shot(209.5,'bay','41 The response',(209,-268,166),(161,-250,162),(100,-49,145),(78,-48,150),43)
shot(216,'bay','42 After shift',(0,-289,159),(14,-714,259),(100,-34,143),(0,130,233),30,5.6)
shot(224,'world','43 One lit home among thousands',(16830,-6020,722),(13180,-8600,2180),(17020,-4910,462),(16460,2000,-35),33,6.3)
cuts=seq.add_track(u.MovieSceneCameraCutTrack);marks=[]
for i,(f0,site,n,p0,p1,a0,a1,lens,stop) in enumerate(shots):
 hi=shots[i+1][0] if i+1<len(shots) else N;o=sites.get(site,(0,0,0))
 cam=spawn(u.CineCameraActor,n,tuple(a+b for a,b in zip(p0,o)),folder='Cameras / '+site)
 cc=cam.get_cine_camera_component();fb=cc.filmback;fb.sensor_width=36;fb.sensor_height=20.25;cc.filmback=fb;cc.current_focal_length=lens;cc.current_aperture=stop
 fs=cc.focus_settings;fs.focus_method=u.CameraFocusMethod.MANUAL;cc.focus_settings=fs
 b,ch=transform(cam,f0,hi);s=cuts.add_section();s.set_range(f0,hi);s.set_camera_binding_id(seq.get_binding_id(b))
 fc=prop(b,cc,'ManualFocusDistance','FocusSettings.ManualFocusDistance');lastyaw=None
 for frame in sorted({*range(f0,hi,4),hi}):
  t=frame/24;q=(frame-f0)/(hi-f0);e=q*q*(3-2*q);offset=(dist(t),0,railz(t)*.75) if site=='ride' else o
  p=[x+(y-x)*e+d for x,y,d in zip(p0,p1,offset)];target=[x+(y-x)*e+d for x,y,d in zip(a0,a1,offset)]
  r=u.MathLibrary.find_look_at_rotation(V(*p),V(*target));yaw=r.yaw
  if lastyaw is not None:yaw+=round((lastyaw-yaw)/360)*360
  lastyaw=yaw
  for c,v in zip(ch,(*p,0,r.pitch,yaw)):key(c,frame,v)
  key(fc,frame,math.dist(p,target))
 m=u.MovieSceneMarkedFrame();m.frame_number=u.FrameNumber(f0);m.label=n;seq.add_marked_frame(m);marks.append((f0,hi,n))
for name,label,start in [('Conversation','Jay and Ryder / recorded performance',36),('X999','X-999 / music',0),('TransitAir','Carriage / mechanical ambience',0)]:
 w=load(P+'/SW_'+name);tr=seq.add_track(u.MovieSceneAudioTrack);tr.set_display_name(label);s=tr.add_section();s.set_sound(w);s.set_range(start,min(N,start+math.ceil(w.duration*24)))
s=seq.add_track(u.MovieSceneFadeTrack).add_section();s.set_range(0,N);ch=s.get_all_channels()[0]
for f,v in [(0,.82),(22,0),(N-60,0),(N-1,1)]:key(ch,f,v)
save(seq)
sa=spawn(u.LevelSequenceActor,'Beneath the Neon / Play in Editor',(0,0,0));sa.set_sequence(seq)
ps=sa.get_editor_property('playback_settings');ps.auto_play=True;sa.set_editor_property('playback_settings',ps)
U.set_level_viewport_camera_info(V(82,40,225),u.MathLibrary.find_look_at_rotation(V(82,40,225),V(-42,84,215)))
assert L.save_current_level()
for name,step,width,samples in [('Review',48,960,1),('Master',1,1920,2)]:
 cfg=authored('MRQ_Neon'+name,u.MoviePipelinePrimaryConfig,u.MoviePipelinePrimaryConfigFactory())
 dest=cfg.find_or_add_setting_by_class(u.MoviePipelineOutputSetting);dest.output_directory=u.DirectoryPath(str(D.parent/'Frames'/name));dest.output_resolution=u.IntPoint(width,width*9//16);dest.file_name_format='{frame_number}';dest.zero_pad_frame_numbers=6;dest.output_frame_step=step;dest.flush_disk_writes_per_shot=True
 cfg.find_or_add_setting_by_class(u.MoviePipelineDeferredPassBase);cfg.find_or_add_setting_by_class(u.MoviePipelineImageSequenceOutput_JPG)
 aa=cfg.find_or_add_setting_by_class(u.MoviePipelineAntiAliasingSetting);aa.temporal_sample_count=samples;aa.spatial_sample_count=1;aa.engine_warm_up_count=10;aa.render_warm_up_count=5
 cv=cfg.find_or_add_setting_by_class(u.MoviePipelineConsoleVariableSetting)
 for k,v in {'r.AntiAliasingMethod':2,'r.ReflectionMethod':1,'r.Lumen.Reflections.DownsampleFactor':1,'r.DepthOfFieldQuality':2,'r.VolumetricFog.GridPixelSize':8,'r.VolumetricFog.GridSizeZ':64,'r.Shadow.Virtual.Enable':0,'r.HairStrands.Visibility.MSAA.MeanSamplePerPixel':.26}.items():cv.add_or_update_console_variable(k,float(v))
 save(cfg)
(D/'edit.json').write_text(json.dumps(marks,indent=2));print('BENEATH THE NEON READY',len(shots),N,len(seq.get_bindings()))
