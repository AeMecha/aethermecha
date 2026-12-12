"""Mix Spyder's complete recognition take at its recorded pace."""
from pathlib import Path
import subprocess

import numpy as np
from scipy.io import wavfile


def recognition_mix(source, rate=48000):
    raw = subprocess.check_output([
        'ffmpeg', '-nostdin', '-v', 'error', '-i', str(source / 'ohno_spyder_v3.mp3'),
        '-ac', '2', '-ar', str(rate), '-f', 'f32le', '-',
    ])
    voice = np.frombuffer(raw, '<f4').reshape(-1, 2).astype(np.float64)
    voice *= 10**(6.95/20)
    level = np.abs(voice)
    voice = np.sign(voice) * np.where(level <= .67, level, .67 + .18*np.tanh((level-.67)/.18))
    mix = np.pad(voice, ((0, round(.28*rate)), (0, 0)))
    for seconds, gain in [(.065, .105), (.132, .063), (.244, .034)]:
        delay = round(seconds*rate)
        mix[delay:delay+len(voice)] += gain*voice[:, ::-1]
    assert np.max(np.abs(mix)) < .988
    return mix


if __name__ == '__main__':
    src = Path(__file__).resolve().parents[1] / 'Source'
    wavfile.write(src / 'Hunt_Recognition.wav', 48000, (recognition_mix(src)*32767).astype('<i2'))
