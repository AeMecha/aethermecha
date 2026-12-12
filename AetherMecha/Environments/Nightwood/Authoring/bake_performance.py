"""Bake the forest song onto a sequence using the existing Lhaeira skeleton."""
import json, gzip, struct
from pathlib import Path
import sys
import unreal as u

D = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(D / 'Authoring'))
import mouth_shading
folder = '/Game/AetherMecha/Environments/Nightwood/Performance'
E = u.EditorAssetLibrary
skel = u.load_asset('/Game/AetherMecha/Characters/Lhaeira/SK_Lhaeira_Skeleton')
mesh = u.load_asset('/Game/AetherMecha/Characters/Lhaeira/SK_Lhaeira')
name = 'A_Lhaeira_DoorBeneathTheNight'
path = folder + '/' + name
factory = u.AnimSequenceFactory()
factory.set_editor_property('target_skeleton', skel)
a = E.load_asset(path) if E.does_asset_exist(path) else u.AssetToolsHelpers.get_asset_tools(
).create_asset(name, folder, u.AnimSequence, factory)
c = a.controller
c.open_bracket('Bake Lhaeira singing and dancing', False)
with gzip.open(D / 'Source/dance.bin.gz', 'rb') as f:
    h = json.loads(f.read(struct.unpack('<I', f.read(4))[0]))
    N = h['frames']
    c.remove_all_bone_tracks(False)
    c.set_frame_rate(u.FrameRate(h['fps'], 1), False)
    c.set_number_of_frames(u.FrameNumber(N - 1), False)
    sc = [u.Vector(1, 1, 1)] * N
    for bone in h['bones']:
        rows = list(struct.iter_unpack('<7f', f.read(N * 28)))
        pos = [u.Vector(*r[:3]) for r in rows]
        rot = [u.Quat(*r[3:]) for r in rows]
        c.add_bone_curve(bone, False)
        assert c.set_bone_track_keys(bone, pos, rot, sc, False), bone
print('BODY_BAKED', N, len(h['bones']))
names = list(mesh.get_all_morph_target_names())
L = u.AnimationLibrary
for suffix, (times, vals) in json.loads((D / 'Source/face_curves.json').read_text()).items():
    key = next(n for n in names if n.endswith(suffix))
    skel.add_curve_meta_data(key)
    skel.set_curve_meta_data_morph_target(key, True)
    if L.does_curve_exist(a, key, u.RawCurveTrackTypes.RCT_FLOAT): L.remove_curve(a, key)
    ident = u.AnimationCurveIdentifier()
    ident.set_curve_identifier(key, u.RawCurveTrackTypes.RCT_FLOAT)
    c.add_curve(ident, 4, False)
    keys = [
        u.RichCurveKey(time=t, value=v, interp_mode=u.RichCurveInterpMode.RCIM_LINEAR)
        for t, v in zip(times, vals)
    ]
    assert c.set_curve_keys(ident, keys, False)
    print('FACECURVE', key, len(vals))
c.close_bracket(False)
assert E.save_loaded_asset(a, False)
E.save_loaded_asset(skel, False)
mouth_shading.bake_head_frame()
print('PERFORMANCE_SAVED', a.get_play_length())
