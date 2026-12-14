"""Window side of the cut. Separate frame clocks for the body poses and the travelling car."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import b, u, G, settings, save
from finish_car import apply


def returns():
    m = b.dup(G + "/M_LowerLineDoublePane", G + "/M_PressureGlass")
    light = b.M.get_material_property_input_node(m, b.PROP.MP_EMISSIVE_COLOR)
    shader = b.M.get_material_property_input_node(
        u.load_asset(G + "/M_LowerLineDoublePane"), b.PROP.MP_EMISSIVE_COLOR
    ).get_editor_property("code")
    light.set_editor_property(
        "code",
        shader.replace(
            "return hue*",
            """
// Moving broken reflections of off-camera illuminated service galleries.
// Perspective from the outside reverses the sign of the oblique projection.
float sx=W.x+E.x*460./max(.27,abs(E.y));
float sz=W.z+E.z*460./max(.27,abs(E.y));
float lane=abs(frac((sx-70.)/318.)-.5);
float frame=exp(-lane*27.)+.24*exp(-abs(lane-.054)*65.);
float rail=.65*exp(-abs(sz-254.)*.115)+.27*exp(-abs(sz-279.)*.19);
float3 wash=lerp(float3(.04,.36,.68),float3(.85,.39,.11),smoothstep(0.,.99,cos(.008*sx)));
float3 gleam=wash*(.56*frame+.35*rail+.077*(1.-smoothstep(.17,.23,lane)))*(.57+.65*F)*exp(-abs(sz-247.)/340.);
return gleam + hue*""",
        ),
    )
    b.M.recompile_material(m)
    b.save(m)
    return m


def link(part, glass):
    assert b.LEVEL.load_level(G + "/L_" + part)
    seq = u.load_asset(G + "/LS_" + part)
    actors = {a.get_actor_label(): a for a in b.ACTORS.get_all_level_actors()}
    apply(actors, {"Window": glass})
    for k in seq.get_bindings():
        for track in k.find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack):
            for s in track.get_sections():
                p = s.params
                label = str(k.get_display_name())
                if label in ("Jay / observation seat", "Ryder / aisle seat"):
                    p.animation = u.load_asset(G + "/A_" + label.split()[0] + "_Warmth")
                    # Reuse the silent tail, never wrap to the earlier performance.
                    p.start_frame_offset = u.FrameNumber(1175040)
                    p.play_rate = u.MovieSceneTimeWarpExtensions.make_time_warp(0.08)
                    s.params = p
                    s.set_range(-12, 505)
                else:
                    s.set_range(-1176, 505)
    if part == "Works":
        for n, v in [
            ("Jay / warm eyelight", 1.65),
            ("Ryder / aisle brass kicker", 3.5),
            ("Jay / window edge", 7.8),
            ("Ryder / window book light", 4.4),
            ("Jay / blue carriage practical", 2.55),
            ("Jay / passing sign", 1.7),
        ]:
            lamp = actors[n].light_component
            lamp.set_intensity(v)
            lamp.set_light_function_material(u.load_asset(G + "/M_GirderShadow"))
    save(seq)


if __name__ == "__main__":
    glass = returns()
    link("Works", glass)
    link("Depths", glass)
    settings("Works", "SeatMatch", 0, 18, 1280, 3)
