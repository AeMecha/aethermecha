"""Original camera takes, in frames at 24 fps, conformed to the uncut KiKi exchange."""
from pathlib import Path
import bisect

root = Path(__file__).resolve().parents[1]
old = (0,63,116,216,282,326,374,435,477,520,545,629,677,720)
new = (0,63,116,170,270,340,395,506,650,798,882,1098,1176,1219)
start = 49
# Boundaries lie in the natural gaps of the uploaded performance.
speaker_starts = (0,4.90,6.64,9.09,10.94,13.96,19.15,24.99,28.8,34.27,43.68)

def remap(v, a=old, b=new):
    i=max(0,min(len(a)-2,bisect.bisect_right(a,v)-1))
    return b[i]+(v-a[i])*(b[i+1]-b[i])/(a[i+1]-a[i])
