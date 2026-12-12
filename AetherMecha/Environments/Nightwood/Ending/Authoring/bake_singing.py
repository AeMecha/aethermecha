"""Set and verify the actual compressed facial animation used in both level sequences."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).parent))
from build_assets import B,ROOT,u,save,load
from geography import N
def bake():
    anim=load(B+'/Performance/A_Lhaeira_Littoral')
    mesh=load(B+'/Performance/SK_Lhaeira_MoonTide')
    ctrl=anim.controller
    values=json.loads((ROOT/'Source/sung_vowels.json').read_text())
    ctrl.open_bracket('Isolated vocal, consonant contact and vowel shaping',False)
    for k,curve in values.items():
        name=next(x for x in mesh.get_all_morph_target_names() if str(x).endswith('Fcl_MTH_'+k))
        assert len(curve)==N
        ident=u.AnimationCurveIdentifier()
        ident.set_curve_identifier(name,u.RawCurveTrackTypes.RCT_FLOAT)
        keys=[u.RichCurveKey(time=j/24,value=v,interp_mode=u.RichCurveInterpMode.RCIM_LINEAR) for j,v in enumerate(curve) if j in (0,N-1) or curve[j-1]!=v or curve[j+1]!=v]
        assert ctrl.set_curve_keys(ident,keys,False)
    ctrl.close_bracket(False)
    save(anim)
    print('SUNG_TRACK_BAKED',N)
if __name__=='__main__':bake()
