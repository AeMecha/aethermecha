"""Recover a varying beat grid from the separated percussion for motion and camera cuts."""
from pathlib import Path
import json, numpy as np
from scipy.io import wavfile
from scipy import signal, ndimage

D = Path(__file__).resolve().parents[1]
p = D / 'Source/timing.json'
tim = json.loads(p.read_text())
sr, x = wavfile.read(Path.home() / '.cache/aethermecha/nightwood/drums.wav')
x = x / 32768
f, t, s = signal.stft(x, sr, nperseg=512, noverlap=432)
mag = np.log1p(np.abs(s) * 300)
flux = np.maximum(0, np.diff(mag, axis=1)).mean(0)
on = ndimage.gaussian_filter1d(flux, 1.6)
on = on / np.maximum(.001, ndimage.maximum_filter1d(on, 2000))
hop = 80 / sr
period = 60 / tim['bpm'] / hop
score = np.zeros(len(on))
prev = np.zeros(len(on), int) - 1
steps = np.arange(int(period * .87),
                  int(period * 1.13) + 1)
for i in range(len(on)):
    ok = steps[steps <= i]
    if len(ok):
        val = score[i - ok] - 26 * np.log(ok / period)**2
        j = np.argmax(val)
        score[i] = .98 * val[j] + on[i]
        prev[i] = i - ok[j]
    else:
        score[i] = on[i]
k = len(on) - 1 - int(np.argmax(score[-int(period):][::-1]))
beats = []
while k >= 0:
    beats.append(float(t[k + 1]))
    k = prev[k]
beats = np.array(beats[::-1])
beats = ndimage.gaussian_filter1d(beats, 1.2, mode='nearest')
beats[0] = beats[1] - np.median(np.diff(beats))
beats[-1] = beats[-2] + np.median(np.diff(beats))
tim['beats'] = np.round(beats, 4).tolist()
p.write_text(json.dumps(tim, separators=(',', ':')))
print('measured half-time median', 30 / np.median(np.diff(beats)), len(beats))
