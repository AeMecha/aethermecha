from carry import *

sys.path.insert(0, str(here.parent / "Purchase"))
import checks

checks.frames = np.arange(80, 337)
for s in "LR":
    hand(s)
    checks.finger_test(*skin(s, checks.frames), s)
