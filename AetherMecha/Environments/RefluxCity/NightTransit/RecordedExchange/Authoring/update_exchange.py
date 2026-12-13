"""Reimport the current mix and update just its two characters' speaking curves."""
from pathlib import Path
import json
import sys
import unreal as u

sys.path.insert(0, str(Path(__file__).resolve().parent))
from edit import root, start
sys.path.insert(0, str(root.parent/'Authoring'))
from assets import B, load, save, tools

dest = B+'/RecordedExchange'
curves = json.loads((root/'Source/Visemes.json').read_text())
models = {
    'Jay':'/Game/AetherMecha/Cinematics/RefluxCity/SensualPrime/HandoffCast/SK_Jay_FlightBomber',
    'Ryder':'/Game/AetherMecha/Characters/Ryder/SK_Ryder',
}
for who,mesh_path in models.items():
    mesh = load(mesh_path)
    anim = load(dest+'/A_'+who+'_TrainExchange_Recorded')
    names = [str(n) for n in mesh.get_all_morph_target_names()]
    controller = anim.controller
    controller.open_bracket('Night Transit dialogue replacement',False)
    for j,vowel in enumerate('AIUEO'):
        name, = [n for n in names if n.endswith('Fcl_MTH_'+vowel)]
        ident = u.AnimationCurveIdentifier()
        ident.set_curve_identifier(name,u.RawCurveTrackTypes.RCT_FLOAT)
        keys = [u.RichCurveKey(time=i/24,value=row[j],interp_mode=u.RichCurveInterpMode.RCIM_LINEAR)
                for i,row in enumerate(curves[who])]
        assert controller.set_curve_keys(ident,keys,False)
    controller.close_bracket(False)
    save(anim)
task=u.AssetImportTask()
task.filename=str(root/'Source/RecordedExchange.wav')
task.destination_path=dest
task.destination_name='SW_RecordedExchange'
task.automated=task.replace_existing=task.save=True
tools.import_asset_tasks([task])
wave=load(dest+'/'+task.destination_name)
wave.set_sound_asset_compression_type(u.SoundAssetCompressionType.PCM)
wave.set_editor_property('loading_behavior',u.SoundWaveLoadingBehavior.FORCE_INLINE)
save(wave)
seq=load(B+'/LS_Jay_NightTransit')
sections=[s for track in seq.find_tracks_by_type(u.MovieSceneAudioTrack) for s in track.get_sections()]
assert any(s.get_start_frame()==start and s.get_sound()==wave for s in sections)
assert abs(wave.duration-46.4)<.001
print('NEW EXCHANGE ON CUE',start,wave.duration)
