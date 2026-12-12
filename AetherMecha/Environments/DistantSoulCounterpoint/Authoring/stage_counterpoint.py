"""Two single-performer sets with independent moving cameras and a shared master clock."""
import os,sys,math,re,json
from pathlib import Path
import unreal as u
src=Path(__file__).resolve().parents[1]/'Source';sets=src.parents[1];oldsrc=sets/'DistantSoulUndergrowth/Source'
def data(p):return json.loads(p.read_text())
which=os.environ.get('COUNTERPOINT_SET');os.environ['DISTANT_SOUL_SET']='Library'
sys.path.insert(0,str(oldsrc.parent/'Authoring'));import stage_duet as S
from stage_duet import E,ed,A,UE,V,add_transform,get,save,section,key,spawn,rehome
previous=S.folder;folder=previous.rsplit('/',1)[0]+'/Counterpoint';end=S.end
tunnel=[(0,'line'),(5.8,'shoes'),(10.7,'rear'),(17.9,'wide'),(26,'three'),(34,'groove'),(42.4,'sign'),(47.5,'full'),(57,'line'),(62,'groove'),(67.1,'verse'),(74,'portrait'),(79.6,'three'),(84.6,'portrait'),(91,'verse'),(97.4,'portrait'),(101,'three'),(106.3,'rear'),(117.3,'full'),(128,'tracking'),(139,'line'),(145.4,'shoes'),(149.8,'groove'),(157.2,'full'),(162.3,'verse'),(168.5,'portrait'),(175.3,'three'),(182.8,'wide'),(192.4,'full'),(201,'verse'),(205.2,'portrait'),(210.2,'three'),(217.8,'roots'),(223.8,'groove'),(229.4,'three'),(233.7,'full'),(238.4,'verse'),(244.9,'groove'),(251.3,'portrait'),(257.3,'full'),(264.6,'tracking'),(269.4,'roots'),(274.2,'rear'),(277.5,'portrait'),(281.2,'verse'),(284.0,'portrait'),(288.1,'three'),(297.5,'wide'),(307.5,'portrait'),(312.8,'rear')]
forest=[(0,'pond'),(8.8,'portrait'),(15.7,'path'),(24,'groove'),(30.7,'pond'),(36.3,'full'),(47.5,'three'),(55.5,'portrait'),(62.8,'wide'),(72.6,'full'),(79.8,'verse'),(85.6,'groove'),(94.3,'three'),(98.4,'portrait'),(105.2,'path'),(110.6,'verse'),(117.9,'portrait'),(124.1,'verse'),(129.4,'three'),(134.8,'portrait'),(139.2,'ruins'),(147.4,'arcade'),(153.7,'full'),(161.3,'groove'),(169.1,'ruins'),(176.7,'portrait'),(182.6,'arcade'),(185.9,'full'),(188.2,'verse'),(194.1,'portrait'),(200.6,'three'),(205.3,'path'),(210.1,'verse'),(215,'portrait'),(220,'arcade'),(224.5,'full'),(229.3,'verse'),(232.9,'groove'),(235.7,'portrait'),(240.0,'three'),(243.3,'verse'),(247.0,'full'),(251.7,'portrait'),(257.8,'groove'),(262.7,'arcade'),(270,'path'),(277.6,'three'),(280.7,'portrait'),(284.2,'full'),(286.5,'verse'),(292.4,'three'),(298.1,'portrait'),(303.2,'wide'),(307.4,'whisper'),(311.1,'ruins'),(315.3,'wide')]
def cue(s):
 if not s:return 0
 hits=[(abs(t-s)-min(1.6,p)*.03,t) for t,p in S.strikes if abs(t-s)<.17]
 return round(24*(min(hits)[1] if hits else s))
def roll(shots):
 frames=[cue(t) for t,_ in shots]+[end]
 return [[a,b,label] for a,b,(_,label) in zip(frames,frames[1:],shots)]
cut=dict(frames=end,speed=S.plan['speed'],Tunnel=roll(tunnel),Forest=roll(forest));(src/'cut.json').write_text(json.dumps(cut,indent=1))
def clone(path):
 dest=folder+'/'+path;return get(dest) if E.does_asset_exist(dest) else E.duplicate_asset(previous+'/'+path,dest)
def cameras(seq,world,who):
 forestview=world=='Forest';heads=data(src/(who+'-head.json'));track=seq.add_track(u.MovieSceneCameraCutTrack)
 # Each camera uses the height of one final panel. Work from eye height for
 # portraits and keep a complete pair of boots in the longer dance takes.
 shots={'verse':(233,208,-10,7,149,152,47),'portrait':(183,170,12,-4,153,157,55),'whisper':(138,126,6,0,149,150,58),
        'three':(342,304,-19,-7,118,134,43),'groove':(477,450,16,2,105,126,35),'full':(525,497,-9,6,109,128,36),
        'path':(530,515,5,-7,93,112,35),'wide':(647,602,-12,5,163,182,33),'tracking':(428,384,-25,-7,111,130,34),
        'rear':(560,520,173,159,148,163,35),'shoes':(258,228,-22,-10,36,42,41)}
 for i,(a,b,kind) in enumerate(cut[world]):
  spec=shots.get(kind);focal=spec[-1] if spec else 36 if kind in ('roots','sign') else 29
  cam=spawn(u.CineCameraActor,f'{world} {i+1:02d} | {kind}');cc=cam.get_cine_camera_component()
  film=cc.filmback;film.sensor_width=23.4;film.sensor_height=15.1875;cc.filmback=film
  cc.current_focal_length=focal;cc.current_aperture=5.3 if kind in ('portrait','whisper','verse') else 7.1
  fs=cc.focus_settings;fs.focus_method=u.CameraFocusMethod.MANUAL;cc.focus_settings=fs
  bind,ch=add_transform(seq,cam,a,b);sc=section(track,a,b);sc.set_camera_binding_id(seq.get_binding_id(bind));comp=seq.add_possessable(cc);comp.set_parent(bind)
  ft=comp.add_track(u.MovieSceneFloatTrack);ft.set_property_name_and_path('ManualFocusDistance','FocusSettings.ManualFocusDistance');fc=section(ft,a,b).get_all_channels()[0];last=None
  for fr in sorted(set([*range(a,b,3),b-1])):
   ease=S.drag(fr/24,a/24,(b-1)/24,kind)
   if forestview:x,y,z,_,_=S.lane(fr)
   else:x,y,_=S.place(fr);z=0.
   p=V(x,y,z);hx,hy,hz=heads[fr]
   if spec:
    r0,r1,a0,a1,z0,z1,_=spec;theta=math.radians(a0+(a1-a0)*ease);r=r0+(r1-r0)*ease
    close=kind in ('portrait','verse','whisper')
    look=hz+(2 if kind=='whisper' else -1.8 if kind=='portrait' else -9.) if close else (128 if kind=='three' else 109 if kind=='tracking' else 32 if kind=='shoes' else 87)
    if who=='Jay' and not close and kind!='shoes':look+=5
    loc=p+V(math.sin(theta)*r,math.cos(theta)*r,z0+(z1-z0)*ease+(.6*(hz-(141 if forestview else 151)) if close else 0))
    aim=p+V(hx*(.77 if close else .34),hy*(.88 if close else .25),look)
   elif kind=='line':
    station=min([1090,3760,5330,7370],key=lambda s:abs(s-S.place((a+b)//2)[1]-280))
    loc=V(-92+47*ease,station-593+114*ease,75+51*ease);aim=V(0,station,156)
   elif kind=='sign':
    loc=V(-140+48*ease,1590,174);aim=V(-476,1813,253)
   elif kind=='roots':
    station=min([3730,4520,5270,5910,6520,7120],key=lambda s:abs(s-S.place((a+b)//2)[1]-215))
    loc=V(-98-52*ease,station-431+62*ease,104+20*ease);aim=V(-337,station+38,143)
   elif kind=='pond':
    loc=V(154-36*ease,247-40*ease,182+21*ease);aim=V(70,-500,138)
   elif kind=='ruins':
    loc=p+V(84-52*ease,445-84*ease,180+24*ease);aim=p+V(-19,-133-78*ease,129+14*ease)
   elif kind=='arcade':
    loc=p+V(-37+49*ease,-429+75*ease,114+27*ease);aim=p+V(13,173+63*ease,140+20*ease)
   else:raise ValueError(kind)
   rr=u.MathLibrary.find_look_at_rotation(loc,aim);yaw=rr.yaw if last is None else last+math.remainder(rr.yaw-last,360);last=yaw
   for c,val in zip(ch,[loc.x,loc.y,loc.z,0.,rr.pitch,yaw]):key(c,fr,val)
   key(fc,fr,(loc-aim).length())
   if fr==a:cam.set_actor_location_and_rotation(loc,rr,False,True)
for world,who in [('Tunnel','Jay'),('Forest','Lhaeira')]:
 if which and which!=world:continue
 E.make_directory(folder);mp=folder+'/L_DistantSoul_'+world
 if not E.does_asset_exist(mp):
  assert ed.load_level(previous+'/L_DistantSoul_'+world)
  assert u.EditorLoadingAndSavingUtils.save_map(UE.get_editor_world(),mp)
 assert ed.load_level(mp)
 seq=clone('LS_DistantSoul_'+world);rig=clone('LS_DistantSoul_'+world+'Environment')
 discard={'Jay | beyond the threshold','Soft return across Jay','Cool edge beyond the door'}
 for tr in list(seq.get_tracks()):
  if isinstance(tr,u.MovieSceneCameraCutTrack):seq.remove_track(tr)
  if isinstance(tr,u.MovieSceneSubTrack):tr.get_sections()[0].set_sequence(rig)
 for bind in list(seq.get_bindings()):
  name=str(bind.get_name())
  if name=='CameraComponent' or bind.get_parent().is_valid() or name in discard or re.match(r'^(Forest|Tunnel) \d+ \|',name):bind.remove();continue
  for tr in bind.get_tracks():
   if isinstance(tr,u.MovieSceneSkeletalAnimationTrack):
    for sc in tr.get_sections():
     p=sc.params;p.animation=get(folder+'/A_DistantSoul_'+who);sc.params=p
 for actor in A.get_all_level_actors():
  label=actor.get_actor_label()
  if label in discard or re.match(r'^(Forest|Tunnel) \d+ \|',label):A.destroy_actor(actor)
 found=S.actor_map();rehome(rig,found);rehome(seq,found);save(rig)
 cameras(seq,world,who);found['Distant Soul | '+world].set_sequence(seq);save(seq);assert ed.save_current_level()
 assert all(seq.locate_bound_objects(bind,UE.get_editor_world()) for bind in seq.get_bindings())
 if world=='Forest':assert 'Jay | beyond the threshold' not in S.actor_map()
 preset=clone('MRQ_DistantSoul_'+world);out=preset.find_or_add_setting_by_class(u.MoviePipelineOutputSetting);out.output_resolution=u.IntPoint(1664,1080)
 out.output_directory=u.DirectoryPath('/mnt/MECHA/AetherMecha/Renders/DistantSoul/Counterpoint/Plates/'+world);save(preset)
 print('COUNTERPOINT_SET',world,len(cut[world]),flush=True)
