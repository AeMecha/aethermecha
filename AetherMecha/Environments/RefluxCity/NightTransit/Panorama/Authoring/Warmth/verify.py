"""Audit the saved takes and generate a handle-safe replacement for the opening shutter."""

from pathlib import Path
import sys, json

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import b, u, N, G, settings, RAW


def audit():
    info = {}
    for part, start, end in [
        ("Coach", 0, 1176),
        ("Works", 0, 330),
        ("Depths", 330, 504),
    ]:
        assert b.LEVEL.load_level(G + "/L_" + part)
        seq = u.load_asset(G + "/LS_" + part)
        assert (start, end) == (seq.get_playback_start(), seq.get_playback_end())
        world = b.EDITOR.get_editor_world()
        missing = [
            str(k.get_display_name())
            for k in seq.get_bindings()
            if not seq.locate_bound_objects(k, world)
        ]
        assert not missing, missing
        cuts = seq.find_tracks_by_type(u.MovieSceneCameraCutTrack)[0].get_sections()
        spans = sorted([s.get_start_frame(), s.get_end_frame()] for s in cuts)
        assert (
            spans[0][0] <= start
            and spans[-1][1] >= end
            and all(a[1] == d[0] for a, d in zip(spans, spans[1:]))
        )
        info[part] = dict(cuts=spans, bindings=len(seq.get_bindings()))
    names = json.loads(
        Path(__file__).with_name("NightTransitInventory.json").read_text()
    )["names"]
    for who, label in [
        ("Jay", "Jay / observation seat"),
        ("Ryder", "Ryder / aisle seat"),
    ]:
        original = u.load_asset(
            N + "/RecordedExchange/A_" + who + "_TrainExchange_Recorded"
        )
        local = u.load_asset(G + "/A_" + who + "_Warmth")
        keys = {}
        for suffix in ["MTH_" + x for x in "AIUEO"] + [
            "EYE_Close",
            "MTH_Up",
            "EYE_Fun",
            "BRW_Fun",
            "BRW_Sorrow",
        ]:
            name = next(n for n in names[label] if n.endswith("Fcl_" + suffix))
            t, v = u.AnimationLibrary.get_float_keys(local, name)
            if len(suffix) == 5:
                t0, v0 = u.AnimationLibrary.get_float_keys(original, name)
                assert list(t0) == list(t) and list(v0) == list(v) and len(v) > 100, (
                    suffix
                )
            keys[suffix] = [len(t), round(max(v), 5)]
        info[who] = keys
    (RAW / "Inspection.json").write_text(json.dumps(info, indent=2))
    print("WARMTH_CHECK", info)


settings("Coach", "First", 0, 1, 1920, 5)
cfg = u.load_asset(G + "/MRQ_First")
cfg.find_or_add_setting_by_class(
    u.MoviePipelineCameraSetting
).shutter_timing = u.MoviePipelineShutterTiming.FRAME_OPEN
b.save(cfg)
audit()
print("WARMTH_READY")
