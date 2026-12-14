import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from stagekit import *

source = b.P + "/Cast"
assert b.LEVEL.load_level(source + "/L_Coach")
seq = load(source + "/LS_Coach")
for key in seq.get_bindings():
    for t in key.find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack):
        for s in t.get_sections():
            a = s.params.animation
            print(
                "SEAT",
                key.get_display_name(),
                a.get_path_name(),
                s.get_start_frame(),
                s.get_end_frame(),
                a.get_number_of_sampled_keys()
                if hasattr(a, "get_number_of_sampled_keys")
                else "-",
                s.params.start_frame_offset,
            )
            print(
                "CONFIG",
                [
                    str(n)
                    for n in u.AnimationLibrary.get_animation_curve_names(
                        a, u.RawCurveTrackTypes.RCT_FLOAT
                    )
                ][:20],
            )
for n in SEATS:
    sk = load(source + "/SK_" + n + "_Cast")
    for s in sk.materials:
        x = s.material_interface
        print(
            "SURF",
            s.material_slot_name,
            x.get_name(),
            x.get_editor_property("parent").get_name()
            if isinstance(x, u.MaterialInstanceConstant)
            else "",
        )
print("WARMTH_READY", G)
ae = u.AnimPoseExtensions
for k in seq.get_bindings():
    if not k.find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack):
        continue
    s = k.find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack)[0].get_sections()[0]
    a = s.params.animation
    print(
        "DETAILS",
        k.get_display_name(),
        a.get_play_length(),
        s.params.play_rate,
        s.params.start_frame_offset.value,
        seq.get_tick_resolution().numerator,
    )
    if "Neoma" in str(k.get_display_name()) or "/ off shift" in str(
        k.get_display_name()
    ):
        print(
            "BONES",
            [
                str(n)
                for n in u.AnimationLibrary.get_animation_track_names(a)
                if "head" in str(n).lower()
                or "neck" in str(n).lower()
                or "eye" in str(n).lower()
            ],
        )
