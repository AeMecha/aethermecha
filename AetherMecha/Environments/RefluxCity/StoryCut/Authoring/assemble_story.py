"""Conform the Reflux City narrative on the approved films' 24 fps clock."""
import argparse
import sys
from pathlib import Path

import numpy as np

CITY = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(CITY / "TheRuby/SpyderTunnel/Authoring"))
from border_publish import FEATURE, SPF, assign, chapters, encode, ff, frames, mux, samples, wav

RENDERS = CITY.parents[1] / "Renders/RefluxCity"
DREAM = RENDERS / "OpeningDream/AzureGate/AetherMecha_Opening_Dream.mp4"
RUBY = RENDERS / "TheRuby/SensualPrime" / FEATURE
RACK = CITY / "TheRuby/AlOffice/Source/Arrival/RackFans_DoorEdit.wav"
TITLE = "AetherMecha_Continuous_Story.mp4"
FPS = 24
DREAM_FRAMES = 1944
PUMP_IN = 9322
BLACK_TRIM = 16


def prepare_opening(work):
    assert frames(DREAM) == DREAM_FRAMES
    picture = work / "opening-1080.mp4"
    encode(picture, "-threads", 8, "-i", DREAM, "-map", "0:v:0", "-vf",
           "scale=1920:804:flags=lanczos,pad=1920:1080:0:138,setsar=1",
           "-frames:v", DREAM_FRAMES)
    assert frames(picture) == DREAM_FRAMES
    return picture


def sound_edit(work, ruby_length):
    opening = samples(DREAM)[:DREAM_FRAMES * SPF].copy()
    feature = samples(RUBY)[:ruby_length * SPF].copy()
    assert len(opening) == DREAM_FRAMES * SPF and len(feature) == ruby_length * SPF

    # Carry a steady piece of the actual server-room fan into the last forest shot.
    # Bring up the location mix across the first five frames of the rack shot.
    lead, handover = 30 * SPF, 5 * SPF
    rack = samples(RACK)[24000:24000 + lead + handover].astype(float)
    ramp = np.linspace(0, 1, lead, endpoint=False)
    opening_tail = opening[-lead:] + rack[:lead] * (0.88 * np.sin(np.pi * ramp / 2) ** 2)[:, None]
    opening[-lead:] = np.clip(np.rint(opening_tail), -32768, 32767)
    t = np.linspace(0, np.pi / 2, handover)[:, None]
    handoff = rack[lead:] * (0.88 * np.cos(t)) + feature[:handover] * np.sin(t)
    feature[:handover] = np.clip(np.rint(handoff), -32768, 32767)

    # The shutdown tail is audible for most of the black. Trim only its quiet
    # end and carry the existing chase pickup six frames ahead of the picture.
    right = (PUMP_IN - 6) * SPF
    left = right - BLACK_TRIM * SPF
    assert np.max(np.abs(feature[left:right].astype(float))) < 420
    edge = 480
    t = np.linspace(0, 1, edge)[:, None]
    feature[left-edge:left] = np.rint((1-t) * feature[left-edge:left] + t * feature[right-edge:right])
    output = work / "story-mix.wav"
    wav(output, np.concatenate((opening, feature[:left], feature[right:])))
    return output


def assemble(work):
    opening = work / "opening-1080.mp4"
    if not opening.exists() or opening.stat().st_mtime < DREAM.stat().st_mtime:
        opening = prepare_opening(work)
    assert frames(opening) == DREAM_FRAMES
    ruby_length = frames(RUBY)
    chapter_list = chapters(RUBY)
    assert any(f == PUMP_IN and "Pump Run" in name for f, name in chapter_list)
    marks = [(0, "Opening Dream"), (42 * FPS, "Azure Gate")]
    for frame, name in chapter_list:
        offset = DREAM_FRAMES - (BLACK_TRIM if frame >= PUMP_IN else 0)
        marks.append((frame + offset, name))
    pieces = [(opening, 0, DREAM_FRAMES), (RUBY, 0, PUMP_IN - BLACK_TRIM),
              (RUBY, PUMP_IN, ruby_length)]
    result = mux(work, TITLE, pieces, sound_edit(work, ruby_length), marks)
    assert chapters(result) == marks
    ff("-xerror", "-threads", 10, "-i", result, "-map", "0:v:0", "-map", "0:a:0", "-f", "null", "-")
    assign(result, RENDERS / TITLE)
    print("Published", RENDERS / TITLE, frames(result), "frames", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path, help="Temporary conform directory")
    parser.add_argument("--opening-only", action="store_true")
    args = parser.parse_args()
    args.work.mkdir(parents=True, exist_ok=True)
    if args.opening_only:
        prepare_opening(args.work)
    else:
        assemble(args.work)
