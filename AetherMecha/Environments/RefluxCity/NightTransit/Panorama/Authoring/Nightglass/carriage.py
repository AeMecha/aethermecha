import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from line import c, STOCK, dress, lights, job, siding

seq, actors = c.clone(STOCK, "Return", "Return", "Coach")
seq.set_playback_start(0)
seq.set_playback_end(1176)
dress(seq, actors, False)
lights(seq, actors, False)
siding(seq, actors)
job("Coach", "Survey", 0, 1176, 1024, 3, 16, True)
job("Coach", "Coaches", 0, 1176)
job("Coach", "First", 0, 1, opening=True)
job("Coach", "TogetherPath", 826, 827, 2560, 36)
job("Coach", "RyderPath", 957, 958, 2560, 36)
job("Coach", "JayPath", 578, 579, 2560, 36)
c.save(seq)
