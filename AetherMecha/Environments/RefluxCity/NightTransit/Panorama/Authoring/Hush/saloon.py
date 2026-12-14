import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from berth import *

seq, actors = c.clone(PRE, "Coach", "Coach", "Coach")
coach(seq, actors)
house(seq, actors)
from outside import returns

returns(actors)
c.save(seq)
for job, size, samples in [
    ("Pair", 1152, 3),
    ("Wide", 1152, 3),
    ("Pane", 1152, 3),
    ("PairPath", 2560, 40),
    ("WidePath", 2560, 36),
    ("PanePath", 1920, 24),
]:
    setup("Coach", job, 826, 827, size, samples)
setup("Coach", "Lines", 716, 922, 1600, 5)
for tag, p, t, l, a in [
    ("Wide", (166, -31, 236), (-86, 57, 214), 26, 5.6),
    ("Pane", (98, 120, 224), (-41, 137, 216), 32, 4.5),
]:
    q = b.dup(G + "/LS_Coach", G + "/LS_" + tag)
    study(q, actors, tag, p, t, l, a)
c.save(seq)
