"""Superimpose the measured, voiced jaw movement on the editable native A-mouth performance."""
from pathlib import Path
import json,bisect
import unreal as u
s=Path(__file__).resolve().parents[1]/'Source'
asset=u.EditorAssetLibrary.load_asset('/Game/AetherMecha/Cinematics/RefluxCity/SensualPrime/Cast/A_Chuck_OnMic')
mesh=u.EditorAssetLibrary.load_asset('/Game/AetherMecha/Characters/Chuck/SK_Chuck')
name=next(n for n in mesh.get_all_morph_target_names() if str(n).endswith('Fcl_MTH_A'))
# Build from the raw phones on every run. The extra jaw motion can never be accumulated twice.
base={0.:0.,6.5:0.,65.:0.};amplitudes=dict(A=0,B=.04,C=.2,D=.78,E=.2,F=.03,G=.035,H=.17,X=0)
for r in json.loads((s/'Chuck_phones.json').read_text())['mouthCues']:
    t=6.5+r['start'];d=r['end']-r['start'];v=amplitudes[r['value']]
    base[round(t+min(.023,d*.25),4)]=v;base[round(t+d-min(.02,d*.24),4)]=v
for t in [12.28,12.56,12.84,13.08,13.38,13.68,13.99]:
    for dx,v in [(-.07,.10),(0,.55),(.095,.22)]:base[round(6.5+t+dx,3)]=v
env=dict(json.loads((s/'Chuck_syllable_dynamics.json').read_text()))
bt,et=sorted(base),sorted(env)
def read(track,times,t):
    i=bisect.bisect_right(times,t)
    if not i:return track[times[0]]
    if i==len(times):return track[times[-1]]
    a,b=times[i-1:i+1];k=(t-a)/(b-a)
    return track[a]+k*(track[b]-track[a])
iden=u.AnimationCurveIdentifier();iden.set_curve_identifier(name,u.RawCurveTrackTypes.RCT_FLOAT)
keys=[u.RichCurveKey(time=t,value=min(.94,read(base,bt,t)+read(env,et,t)),interp_mode=u.RichCurveInterpMode.RCIM_LINEAR) for t in sorted(set(bt+et))]
c=asset.controller;c.open_bracket('Recorded vocal energy and articulated syllables',False);c.set_curve_keys(iden,keys,False);c.close_bracket(False)
assert u.EditorAssetLibrary.save_loaded_asset(asset,False)
print('CHUCK_SYLLABLES',len(keys))
