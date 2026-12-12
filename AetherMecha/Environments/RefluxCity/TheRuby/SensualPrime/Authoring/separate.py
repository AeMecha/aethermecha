"""Separate timing references locally. The final soundtrack always uses the supplied stereo mix."""
import sys, json, subprocess
from pathlib import Path
import numpy as np, torch
from scipy.io import wavfile
from scipy import signal, ndimage
from scipy.interpolate import interp1d

W = Path.home() / '.cache/aethermecha/jay-dreams'
D = Path(__file__).resolve().parents[1]
song = '/home/jasonr/Music/AetherMecha/SensualPrime.mp3'
sys.path.insert(0, str(W))
from hdemucs import hdemucs_high


def decode(sr, ch):
    b = subprocess.check_output([
        'ffmpeg', '-loglevel', 'error', '-i', song, '-map', '0:a:0', '-ar',
        str(sr), '-ac',
        str(ch), '-f', 'f32le', '-'
    ])
    return np.frombuffer(b, '<f4').reshape(-1, ch).T.copy()


rate = 44100
x = decode(rate, 2)
length = x.shape[-1]
dev = 'cuda' if torch.cuda.is_available() else 'cpu'
m = hdemucs_high(sources=['drums', 'bass', 'other', 'vocals'])
m.load_state_dict(torch.load(W / 'hdemucs.pt', weights_only=True, map_location='cpu'))
m.to(dev).eval()
mid = x.mean(axis=0)
mu = mid.mean()
std = mid.std()
step = 8 * rate
window = 10 * rate
overlap = window - step
output = np.zeros((2, length), np.float32)
norm = np.zeros(length, np.float32)
with torch.inference_mode():
    for start in range(0, length, step):
        stop = min(start + window, length)
        q = torch.from_numpy((x[:, start:stop] - mu) / std).to(dev)
        q = torch.nn.functional.pad(q, (0, window - q.shape[1]))
        y = m(q[None])[0][[0, 3]].mean(1).cpu().numpy()[:, :stop - start] * std
        w = np.ones(stop - start, np.float32)
        if start: w[:min(overlap, len(w))] = np.linspace(0, 1, overlap)[:len(w)]
        if stop < length: w[-overlap:] = np.linspace(1, 0, overlap)
        output[:, start:stop] += y * w
        norm[start:stop] += w
output /= np.maximum(norm, 1e-6)
for i, name in enumerate(('drums', 'vocal')):
    v = signal.resample_poly(output[i], 160, 441)
    wavfile.write(Path('/tmp/rubyprime') / (name + '.wav'), 16000, (v / max(.05, abs(v).max()) * 28000).astype('int16'))


