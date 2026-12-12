import unreal as u
from pathlib import Path
import gzip,struct,json
src=Path(__file__).resolve().parents[1]/'Source'
folder='/Game/AetherMecha/Cinematics/DistantSoul/Undergrowth';E=u.EditorAssetLibrary;tools=u.AssetToolsHelpers.get_asset_tools()
def save(a):assert E.save_loaded_asset(a,False)
def get(path):
 a=E.load_asset(path);assert a,path;return a
def keys(anim,mesh,data):
 control=anim.controller
 names=list(mesh.get_all_morph_target_names())
 for suffix,(times,values) in data.items():
  target=next((n for n in names if n.endswith(suffix)),None)
  if not target:continue
  ident=u.AnimationCurveIdentifier();ident.set_curve_identifier(target,u.RawCurveTrackTypes.RCT_FLOAT)
  if not u.AnimationLibrary.does_curve_exist(anim,target,u.RawCurveTrackTypes.RCT_FLOAT):control.add_curve(ident,4,False)
  assert control.set_curve_keys(ident,[u.RichCurveKey(time=t,value=v,interp_mode=u.RichCurveInterpMode.RCIM_LINEAR) for t,v in zip(times,values)],False)
jay=get('/Game/AetherMecha/Characters/Jay/ReferenceEdition/SK_Jay_Reference');lh=get('/Game/AetherMecha/Characters/Lhaeira/SK_Lhaeira')
for who,world,clip,mesh in [('Jay','RefluxCity/DreamsTunnel','A_Jay_DreamsInReflux',jay),('Lhaeira','Nightwood','A_Lhaeira_DoorBeneathTheNight',lh)]:
 path=folder+'/A_DistantSoul_'+who
 obj=get(path) if E.does_asset_exist(path) else E.duplicate_asset('/Game/AetherMecha/Environments/'+world+'/Performance/'+clip,path)
 c=obj.controller;c.open_bracket('Distant Soul sung performance',False)
 if who=='Lhaeira':
  with gzip.open(src/'Trail.motion.gz','rb') as f:
   header=json.loads(f.read(struct.unpack('<I',f.read(4))[0]));n=header['frames'];scale=[u.Vector(1,1,1)]*n
   for bone in header['bones']:
    rows=list(struct.iter_unpack('<7f',f.read(n*28)))
    assert c.set_bone_track_keys(bone,[u.Vector(*r[:3]) for r in rows],[u.Quat(*r[3:]) for r in rows],scale,False),bone
  orient=list(struct.iter_unpack('<4f',(src/'head_orientation.f32').read_bytes()))
  for col,axis in enumerate('XYZW'):
   ident=u.AnimationCurveIdentifier();ident.set_curve_identifier('MouthHead'+axis,u.RawCurveTrackTypes.RCT_FLOAT)
   assert c.set_curve_keys(ident,[u.RichCurveKey(time=i/30,value=q[col],interp_mode=u.RichCurveInterpMode.RCIM_LINEAR) for i,q in enumerate(orient)],False)
 keys(obj,mesh,json.loads((src/(who+'-mouth.json')).read_text()));c.close_bracket(False);save(obj)
 print('DUET_VOCAL',who,obj.get_play_length())
name='A_DistantSoul_ClearingJay';path=folder+'/'+name
fac=u.AnimSequenceFactory();fac.target_skeleton=jay.skeleton
a=get(path) if E.does_asset_exist(path) else tools.create_asset(name,folder,u.AnimSequence,fac)
with gzip.open(src/'Glade.motion.gz','rb') as f:
 h=json.loads(f.read(struct.unpack('<I',f.read(4))[0]));n=h['frames']
 c=a.controller;c.open_bracket('The clearing duet',False);c.remove_all_bone_tracks(False)
 c.set_frame_rate(u.FrameRate(30,1),False);c.set_number_of_frames(u.FrameNumber(n-1),False)
 scales=[u.Vector(1,1,1)]*n
 for name in h['bones']:
  rows=list(struct.iter_unpack('<7f',f.read(n*28)));c.add_bone_curve(name,False)
  assert c.set_bone_track_keys(name,[u.Vector(*q[:3]) for q in rows],[u.Quat(*q[3:]) for q in rows],scales,False)
 keys(a,jay,h['curves']);c.close_bracket(False);save(a)
print('UNDERGROWTH_PERFORMANCES_READY')
