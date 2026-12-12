"""Separate timing references locally. The final soundtrack always uses the supplied stereo mix."""
import sys, json, subprocess
from pathlib import Path
import numpy as np, torch
from scipy.io import wavfile
from scipy import signal, ndimage
from scipy.interpolate import interp1d

W = Path.home() / '.cache/aethermecha/nightwood'
D = Path(__file__).resolve().parents[1]
song = '/home/jasonr/Music/AetherMecha/The Door Beneath the Night.mp3'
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
    wavfile.write(W / (name + '.wav'), 16000, (v / max(.05, abs(v).max()) * 28000).astype('int16'))


def envelope(v):
    blocks = np.array_split(v[:len(v) // 441 * 441], len(v) // 441)
    return np.sqrt(np.mean(np.square(np.asarray(blocks)), axis=1))


vr = envelope(output[1])
dr = envelope(output[0])
rms = envelope(mid)
hz = 100
# Use the separated percussion transients to fit a musical pulse and phase.
freq, tt, st = signal.stft(output[0, ::4], rate / 4, nperseg=1024, noverlap=914)
mag = np.log1p(abs(st) * 500)
flux = np.maximum(0, np.diff(mag, axis=1)).mean(axis=0)
f = interp1d(tt[1:], flux, bounds_error=False, fill_value=0)(np.arange(len(dr)) / 100)
corr = signal.correlate(f - f.mean(), f - f.mean(), mode='full', method='fft')[len(f) - 1:]
peaks = signal.find_peaks(corr[35:131])[0] + 35
print('percussion lags',
      sorted([(round(corr[i], 2), i, round(6000 / i, 2)) for i in peaks], reverse=True)[:8])
sco = []
# Refine tempo at sub-sample resolution over the entire track.
times = (np.arange(len(f)) / 100)[::2]
wf = f[::2]
for bpm in np.arange(54, 159, .04):
    z = np.sum(wf * np.exp(2j * np.pi * times * bpm / 60))
    sco.append((abs(z), bpm, np.angle(z) % (2 * np.pi)))
amp, bpm, phase = max(sco)
beat = 60 / bpm
offset = phase / (2 * np.pi) * beat
print('beat', bpm, offset, 'voice quantiles', np.percentile(vr, [5, 20, 40, 80, 98]))
voice = np.clip((20 * np.log10(vr + .00001) + 51) / 30, 0, 1)
mix = np.clip((20 * np.log10(rms + .00001) + 33) / 21, 0, 1)
times = np.arange(0, length / rate, 1 / 24)
obj = {
    'duration':
    length / rate,
    'bpm':
    round(bpm, 4),
    'beat_offset':
    offset,
    'voice':
    np.round(np.interp(times,
                       np.arange(len(vr)) * .01, ndimage.gaussian_filter1d(voice, 3)), 3).tolist(),
    'energy':
    np.round(np.interp(times,
                       np.arange(len(rms)) * .01, ndimage.gaussian_filter1d(mix, 55)), 3).tolist()
}
(D / 'Source/timing.json').write_text(json.dumps(obj, separators=(',', ':')))
tags = json.loads(
    subprocess.check_output(
        ['ffprobe', '-v', 'error', '-show_entries', 'format_tags', '-of', 'json',
         song]))['format']['tags']
(W / 'words.txt').write_text('\n'.join(l for l in tags['lyrics-eng'].splitlines()
                                       if not l.lstrip().startswith('[')))
subprocess.run([
    '/mnt/MECHA/Applications/Rhubarb-Lip-Sync-1.14.0-Linux/rhubarb', '-r', 'pocketSphinx',
    '--dialogFile',
    str(W / 'words.txt'), '--extendedShapes', 'GHX', '-f', 'json', '-o',
    str(D / 'Source/mouth.json'),
    str(W / 'vocal.wav')
],
               check=True)
