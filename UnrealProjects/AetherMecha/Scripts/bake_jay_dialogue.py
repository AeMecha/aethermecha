"""Bake Rhubarb mouth cues onto a copy of a Jay body animation in Unreal Editor."""
import json
from pathlib import Path

import unreal


SHAPES = dict(zip("ABCDEFGH", (
    "LipsTogether", "Consonant", "Wide", "Open", "Round", "Pucker", "LipBite", "Tongue",
)))


def bake_dialogue(cue_file, source, destination, start_seconds=0.0):
    cues = json.loads(Path(cue_file).read_text())["mouthCues"]
    assets = unreal.EditorAssetLibrary
    library = unreal.AnimationLibrary
    body = unreal.load_asset(source)
    if not cues or not isinstance(body, unreal.AnimSequence) or assets.does_asset_exist(destination):
        raise ValueError("Supply mouth cues, a body animation and a new destination asset.")
    if start_seconds < 0 or start_seconds + cues[-1]["end"] > body.get_play_length():
        raise ValueError("The dialogue extends beyond the body animation.")
    keys = [(0.0, "X")]
    if start_seconds:
        keys.append((start_seconds, "X"))
    previous_end = 0.0
    for cue in cues:
        first, last, value = cue["start"], cue["end"], cue["value"]
        if first < previous_end or last <= first or (value != "X" and value not in SHAPES):
            raise ValueError(f"Invalid mouth cue {cue}")
        if first > previous_end:
            keys.extend([(start_seconds + previous_end, "X"), (start_seconds + first, "X")])
        previous_end = last
        ease = min(0.035, (last - first) * 0.35)
        keys.extend([(start_seconds + first + ease, value), (start_seconds + last - ease, value)])
    keys.append((start_seconds + cues[-1]["end"], "X"))
    animation = assets.duplicate_asset(source, destination)
    keys = sorted(dict(keys).items())
    skeleton = body.get_editor_property("skeleton")
    for letter, shape in SHAPES.items():
        name = "Jay_" + shape
        skeleton.add_curve_meta_data(name)
        skeleton.set_curve_meta_data_morph_target(name, True)
        library.add_curve(animation, name)
        library.add_float_curve_keys(animation, name, [t for t, _ in keys],
                                     [float(value == letter) for _, value in keys])
    if not all(assets.save_loaded_asset(a, False) for a in (skeleton, animation)):
        raise RuntimeError("Could not save Jay's dialogue animation.")
    return animation
