import unreal as u,json,gzip,math
from pathlib import Path
S=Path(__file__).resolve().parents[1]/'Source';B='/Game/AetherMecha/Cinematics/RefluxCity/SensualPrime'
E=u.EditorAssetLibrary;T=u.AssetToolsHelpers.get_asset_tools();L=u.MaterialEditingLibrary
def load(p):
 a=E.load_asset(p);assert a,p;return a
def save(o):assert E.save_loaded_asset(o,False)
def import_performance(file):
 d=json.load(gzip.open(file,'rt'));name=file.name.split('.')[0];p=B+'/Cast/'+name
 if E.does_asset_exist(p):anim=load(p)
 else:
  fac=u.AnimSequenceFactory();fac.target_skeleton=load(d['sk']);anim=T.create_asset(name,B+'/Cast',u.AnimSequence,fac)
 c=anim.controller;c.open_bracket('Perform '+name,False);c.remove_all_bone_tracks(False)
 c.set_frame_rate(u.FrameRate(120,1),False);c.set_number_of_frames(u.FrameNumber(120),False);c.set_frame_rate(u.FrameRate(24,1),False);c.set_number_of_frames(u.FrameNumber(d['N']-1),False)
 for bone,rows in d['tracks'].items():
  c.add_bone_curve(bone,False);assert c.set_bone_track_keys(bone,[u.Vector(*r[:3]) for r in rows],[u.Quat(*r[3:7]) for r in rows],[u.Vector(*r[7:]) for r in rows],False)
 for suffix,pts in ({} if name=='A_BarPatron' else d.get('face',{})).items():
  mesh=load(d['mesh']);n=next(n for n in mesh.get_all_morph_target_names() if str(n).endswith(suffix));ident=u.AnimationCurveIdentifier();ident.set_curve_identifier(n,u.RawCurveTrackTypes.RCT_FLOAT)
  if not u.AnimationLibrary.does_curve_exist(anim,n,u.RawCurveTrackTypes.RCT_FLOAT):c.add_curve(ident,4,False)
  c.set_curve_keys(ident,[u.RichCurveKey(time=t,value=v,interp_mode=u.RichCurveInterpMode.RCIM_LINEAR) for t,v in pts],False)
 c.close_bracket(False);save(anim)

if __name__=='__main__':
 for name in json.loads((S/'duet_envelopes.json').read_text()):
  import_performance(S/(name+'.json.gz'))
 print('PARTNER_VARIATIONS_READY')
