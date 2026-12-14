"""Two viewpoints in the works and the camera above the night market."""

import sys, math
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path[:0] = [str(here), str(here.parent / "Passage")]
from common import (
    b,
    u,
    clone,
    settings,
    key,
    constant,
    transform,
    lens,
    binding,
    rail,
    SOURCE,
    save,
    G,
)
from take import pose, rotor
from finish_car import apply


def gate(part, f):
    if part == "Works" and f < 186:
        # The west rail. Match the line of sight through the rear of the front coach.
        x, z = rail(f, True)
        q = f / 186
        eye = (
            x - 439 - 1730 * q,
            -524 - 1640 * q,
            237 + 495 * q**1.6 if q > 0 else 237,
        )
        aim = (x + 110 + 680 * q, 40 + 101 * q, 203 + 155 * q)
        r = u.MathLibrary.find_look_at_rotation(b.V(*eye), b.V(*aim))
        return (*eye, r.pitch, r.yaw, 35 - 3 * q, math.dist(eye, aim))
    if part == "Works":
        t = (f - 186) / 144
        return pose(271 + 119 * t)
    # Cross the lower support. Let the tram move independently into upper right.
    q = (f - 408) / 173
    return (
        19700 + 506 * q,
        -5400 - 344 * q,
        6360 + 330 * q,
        -53.4 - 2.75 * q,
        122 - 3.12 * q,
        19.5 - 0.92 * q,
        8550 + 312 * q,
    )


def prep(part, src, level, start, end):
    seq, actors = clone(b.P + "/" + src, level, level, part)
    seq.set_playback_start(start)
    seq.set_playback_end(end)
    # Continue the running intake beyond the original six-second research take.
    wheel = transform(binding(seq, "PH09 Running impeller")).get_all_channels()[4]
    constant(wheel, 0)
    for f in range(-3, 507):
        key(wheel, f, rotor(f))
    k = binding(seq, SOURCE)
    c = transform(k).get_all_channels()
    fl = lens(seq, k)
    channels = [*c[:6], fl["CurrentFocalLength"], fl["ManualFocusDistance"]]
    for ch in channels:
        constant(ch, 0)
    for f in range(start - 3, end + 3):
        x, y, z, p, yaw, mm, focus = gate(part, f)
        for ch, v in zip(channels, [x, y, z, 0, p, yaw, mm, focus]):
            key(ch, f, v)
    # No samples straddle the reverse angle. A camera cut resets temporal history.
    if part == "Works":
        cuts = seq.find_tracks_by_type(u.MovieSceneCameraCutTrack)[0]
        s = cuts.get_sections()[0]
        s.set_range(0, 186)
        if len(cuts.get_sections()) == 1:
            t = cuts.add_section()
            t.set_range(186, 330)
            t.set_camera_binding_id(seq.get_binding_id(k))
        for ch in channels:
            for p in ch.get_keys():
                if p.get_time().frame_number.value == 185:
                    p.set_interpolation_mode(u.RichCurveInterpMode.RCIM_CONSTANT)
    apply(
        actors,
        {
            "Window": u.load_asset(G + "/M_LowerLineDoublePane"),
            "Coat": u.load_asset(G + "/MI_ChannelWeave"),
        },
    )
    vol = actors["Night stock"]
    pp = vol.get_editor_property("settings")
    for n, v in [
        ("bloom_intensity", 0.0),
        ("film_grain_intensity", 0.0),
        ("motion_blur_amount", 0.41),
    ]:
        pp.set_editor_property("override_" + n, True)
        pp.set_editor_property(n, v)
    vol.set_editor_property("settings", pp)
    x, y, z, p, yaw, mm, d = gate(part, 247 if part == "Works" else 408)
    b.EDITOR.set_level_viewport_camera_info(b.V(x, y, z), u.Rotator(pitch=p, yaw=yaw))
    for name, f in (
        [("Threshold", 7), ("Span", 164), ("Intake", 249)]
        if part == "Works"
        else [("Drop", 408), ("Far", 478)]
    ):
        settings(part, name, f - 2, f + 1)
    if part == "Depths":
        settings(part, "DropDepth", 408, 409)
        settings(part, "DropPath", 408, 409, 2560, 40)
    else:
        settings(part, "IntakePath", 249, 250, 2560, 40)
    save(seq)


if __name__ == "__main__":
    prep("Works", "Passage", "Passage", 0, 330)
    prep("Depths", "NightMarket", "Wide", 330, 504)
