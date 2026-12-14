from pathlib import Path
import sys, math

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import u, b, clone, save, settings, N, binding, key, rail, constant
from finish_car import car_materials, apply

seq, actors = clone(N, "NightTransit", "Jay_NightTransit", "Coach")
apply(actors, car_materials())
seq.set_playback_end(1176)
pp = actors["Night stock"].get_editor_property("settings")
for k, v in [
    ("bloom_intensity", 0.16),
    ("film_grain_intensity", 0.0),
    ("auto_exposure_bias", -1.36),
    ("vignette_intensity", 0.21),
    ("motion_blur_amount", 0.36),
]:
    pp.set_editor_property("override_" + k, True)
    pp.set_editor_property(k, v)
actors["Night stock"].set_editor_property("settings", pp)


def pool(x, center, width):
    return math.exp(-(((x - center) / width) ** 2))


# Restrict the warmth to the seats and the west side of the lead car.
for name, rgb, base in [
    ("Jay / warm eyelight", (1.0, 0.574, 0.285), 2.65),
    ("Ryder / aisle brass kicker", (1.0, 0.47, 0.177), 6.1),
    ("Jay / window edge", (0.112, 0.52, 0.81), 7.8),
    ("Ryder / window book light", (0.13, 0.44, 0.71), 5.8),
    ("Jay / blue carriage practical", (0.27, 0.52, 0.73), 2.7),
    ("Jay / passing sign", (0.046, 0.37, 0.8), 4.0),
]:
    a = actors[name]
    a.light_component.set_light_color(b.COLOR(*rgb, 1))
    parent = binding(seq, name)
    k = next(k for k in seq.get_bindings() if k.get_parent() == parent)
    channel = (
        k.find_tracks_by_type(u.MovieSceneFloatTrack)[0]
        .get_sections()[0]
        .get_all_channels()[0]
    )
    constant(channel, base)
    for f in range(0, 1220, 2):
        x = rail(f)[0] - 44
        rooms = (
            0.63 * pool(x, 1400, 565)
            + 0.87 * pool(x, 3370, 440)
            + pool(x, 6570, 550)
            + 0.71 * pool(x, 7300, 480)
        )
        cool = (
            0.46
            + 0.47 * pool(x, 2700, 515)
            + 0.54 * pool(x, 4930, 580)
            + 0.44 * pool(x, 8850, 710)
        )
        shade = (
            1
            - 0.33 * pool(x, 1800, 140)
            - 0.34 * pool(x, 5830, 190)
            - 0.47 * pool(x, 7690, 175)
            - 0.20 * pool(x, 9300, 92)
        )
        v = (
            0.52 + 0.80 * rooms
            if rgb[0] == 1
            else (cool if "passing" in name else 0.75 + 0.32 * cool)
        )
        key(channel, f, base * v * shade)
for job, start, end in [("Seats", 214, 218), ("Last", 1126, 1130), ("Face", 591, 595)]:
    settings("Coach", job, start, end)
from acting import treat

treat(seq, actors)
save(seq)
