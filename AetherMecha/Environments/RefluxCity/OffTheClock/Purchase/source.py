"""Reassemble the approved PCM from its versioned component WAVs on a clean checkout."""

import sys
from pathlib import Path
import numpy as np
from scipy.io import wavfile

home = Path(__file__).resolve().parent
parent = home.parent / "Meridian"
sys.path.insert(0, str(parent))
from blocking import cues, parts
from audio import scratch as original

scratch = original.parent / "Purchase"
film = home.parents[3] / "Renders/RefluxCity/OffTheClock"


def master():
    reels = []
    for part, n in parts.items():
        mix = np.zeros((n * 2000, 2))
        for label, start, level in cues(part):
            rate, data = wavfile.read(parent / "Sound" / (label + ".wav"))
            assert rate == 48000
            if data.ndim == 1:
                data = data[:, None]
            mix[start * 2000 : start * 2000 + len(data)] += level * data / 32768
        assert abs(mix).max() < 1
        reels.append(np.int16(mix * 32767))
    base = np.concatenate(reels)
    if (original / "Clock.wav").is_file():
        sr, approved = wavfile.read(original / "Clock.wav")
        assert sr == 48000 and np.array_equal(base, approved)
    return base
