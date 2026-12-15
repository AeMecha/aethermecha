"""Add only the two halves of the wind recording to separate copies of the door reels."""

import sys, math
from pathlib import Path

home = Path(__file__).resolve().parent
parent = home.parent / "Meridian"
sys.path[:0] = [str(parent), str(home.parent / "Contacts")]
import salvage
from workshop import *
import workshop

G = c.G = workshop.G = G0 + "/Aside"
raw = c.RAW = c.RAW.parent / "Aside"
src = (parent / "play.py").read_text()
exec(src[src.index("def audio(") : src.index("def move(")])
for part, label, start in [("Delivery", "AlleyIn", 326), ("Supper", "AlleyOut", 0)]:
    seq, actors = c.clone(G0 + "/Meridian", part, part, part)
    for tr in seq.find_tracks_by_type(u.MovieSceneAudioTrack):
        if str(tr.get_display_name()) == label:
            seq.remove_track(tr)
    audio(seq, label, start, 1.0)
    c.save(seq)
    print("HOME_READY", part, label, start)
