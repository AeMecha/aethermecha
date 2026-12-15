"""A single, quiet metal stop on the final 1.3 mm at f313, before the ratchet strokes."""

from pathlib import Path
import numpy as np
from scipy.io import wavfile


def seat(dry):
    sr, source = wavfile.read(
        Path(__file__).resolve().parent.parent / "Meridian/Sound/Pawl.wav"
    )
    assert sr == 48000 and source.shape[1] == 2 and dry.dtype == np.int16
    # Isolate one tooth, retain the existing stereo spread, taper to silence.
    a = source[6640:9070].astype(float)
    sample = np.arange(len(a))[:, None]
    a *= (
        np.minimum(1, sample / 46)
        * np.exp(-sample / 537)
        * np.minimum(1, (len(a) - sample - 1) / 520)
    )
    a *= 973.0 / abs(a).max()
    start = 313 * 2000
    out = dry.copy()
    mix = dry[start : start + len(a)] + a
    assert abs(mix).max() < 32767
    out[start : start + len(a)] = np.rint(mix).astype(np.int16)
    return out
