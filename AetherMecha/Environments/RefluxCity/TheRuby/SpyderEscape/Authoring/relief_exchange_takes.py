import gzip,json,unreal as u
from pathlib import Path
D=Path(__file__).resolve().parents[1]/'Source/Relief';dst='/Game/AetherMecha/Cinematics/RefluxCity/SpyderEscape/Relief';E=u.EditorAssetLibrary
def asset(n):return E.load_asset(dst+'/'+n)
for take,baseline,overlay in [('A_Watch_GuideAndFall','A_Watch_RailImpact','VR_GuideOverlay'),('A_Resident_ShutterHands','A_VR_Resident9','VR_ShelterFingers'),('A_Watch_CoverAtGate','A_Watch_Breach5','VR_RearGuardFire')]:
 an=asset(take) if E.does_asset_exist(dst+'/'+take) else E.duplicate_asset(dst+'/'+baseline,dst+'/'+take)
 ctl=an.controller;ctl.open_bracket('Performance pickup',False)
 for n,rows in json.load(gzip.open(D/(overlay+'.json.gz'),'rt')).items():
  args=(n,[u.Vector(*v[:3]) for v in rows],[u.Quat(*v[3:7]) for v in rows],[u.Vector(*v[7:]) for v in rows],False)
  try:ok=ctl.set_bone_track_keys(*args)
  except RuntimeError:ok=False
  if not ok:ctl.add_bone_curve(n,False);assert ctl.set_bone_track_keys(*args),n
 ctl.close_bracket(False);assert E.save_loaded_asset(an,False)
print('EX47 SUCCESS')
