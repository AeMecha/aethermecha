import unreal as u,gzip,struct,json
from pathlib import Path
src=Path(__file__).resolve().parents[1]/'Source';E=u.EditorAssetLibrary
prev='/Game/AetherMecha/Cinematics/DistantSoul/Undergrowth';folder=prev.rsplit('/',1)[0]+'/Counterpoint'
for who in ('Jay','Lhaeira'):
 name='/A_DistantSoul_'+who;path=folder+name
 anim=E.load_asset(path) if E.does_asset_exist(path) else E.duplicate_asset(prev+name,path)
 c=anim.controller;c.open_bracket('Counterpoint | drum-mapped capture',False)
 with gzip.open(src/(who+'.motion.gz'),'rb') as f:
  hdr=json.loads(f.read(struct.unpack('<I',f.read(4))[0]));n=hdr['frames'];scale=[u.Vector(1,1,1)]*n
  for bone in hdr['bones']:
   rows=list(struct.iter_unpack('<7f',f.read(n*28)))
   assert c.set_bone_track_keys(bone,[u.Vector(*r[:3]) for r in rows],[u.Quat(*r[3:]) for r in rows],scale,False),bone
 if who=='Lhaeira':
  buf=list(struct.iter_unpack('<4f',(src/'head.f32').read_bytes()))
  for i,axis in enumerate('XYZW'):
   ident=u.AnimationCurveIdentifier();ident.set_curve_identifier('MouthHead'+axis,u.RawCurveTrackTypes.RCT_FLOAT)
   assert c.set_curve_keys(ident,[u.RichCurveKey(time=f/30,value=q[i],interp_mode=u.RichCurveInterpMode.RCIM_LINEAR) for f,q in enumerate(buf)],False)
 c.close_bracket(False);assert E.save_loaded_asset(anim,False);print('COUNTERPOINT_DANCE',who,n)
