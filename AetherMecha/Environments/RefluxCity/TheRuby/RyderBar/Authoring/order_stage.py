"""Replace Ryder’s speech curves and room-rendered dialogue in the existing bar scene."""
from pathlib import Path
import gzip,json,unreal as u
S=Path(__file__).resolve().parents[1]/'Source'
B='/Game/AetherMecha/Cinematics/RefluxCity/RyderBar'
E=u.EditorAssetLibrary;T=u.AssetToolsHelpers.get_asset_tools()
sk=E.load_asset('/Game/AetherMecha/Characters/Ryder/SK_Ryder');a=E.load_asset(B+'/Performance/A_Ryder_AzureCloud')
curves=json.load(gzip.open(S/'Ryder.json.gz','rt'))['face'];c=a.controller;c.open_bracket('Azure Cloud replacement order',False)
for v in 'AIUEO':
    suffix='Fcl_MTH_'+v;name=next(n for n in sk.get_all_morph_target_names() if str(n).endswith(suffix));times,values=curves[suffix]
    ident=u.AnimationCurveIdentifier();ident.set_curve_identifier(name,u.RawCurveTrackTypes.RCT_FLOAT)
    assert c.set_curve_keys(ident,[u.RichCurveKey(time=t,value=y,interp_mode=u.RichCurveInterpMode.RCIM_LINEAR) for t,y in zip(times,values)],False)
c.close_bracket(False);assert E.save_loaded_asset(a,False)
task=u.AssetImportTask();task.filename=str(S/'Ryder_AtTheBar.wav');task.destination_path=B+'/Audio';task.destination_name='SW_Ryder_AtTheBar';task.automated=task.replace_existing=task.save=True
T.import_asset_tasks([task]);sound=E.load_asset(B+'/Audio/SW_Ryder_AtTheBar');sound.set_sound_asset_compression_type(u.SoundAssetCompressionType.PCM);sound.set_editor_property('loading_behavior',u.SoundWaveLoadingBehavior.FORCE_INLINE);assert E.save_loaded_asset(sound,False)
s=E.load_asset(B+'/Edit/LS_Ryder_AzureCloud');section=next(t for t in s.find_tracks_by_type(u.MovieSceneAudioTrack) if str(t.get_display_name()).lower().startswith('ryder')).get_sections()[0]
import math
section.set_sound(sound);section.set_end_frame(section.get_start_frame()+math.ceil(sound.duration*24))
assert E.save_loaded_asset(s,False);print('RYDER CUE',section.get_start_frame(),sound.duration);print('BORDER OK')
