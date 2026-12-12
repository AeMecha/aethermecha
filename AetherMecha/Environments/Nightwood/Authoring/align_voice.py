"""Use vocal-stem acoustic evidence to supplement sustained singing and Rhubarb consonants."""
from pathlib import Path
import numpy as np, torch, json, re
from scipy.io import wavfile
from scipy.ndimage import gaussian_filter1d
from transformers import Wav2Vec2ForCTC

D = Path(__file__).resolve().parents[1]
W = Path.home() / '.cache/aethermecha/nightwood'
dev = 'cuda' if torch.cuda.is_available() else 'cpu'
m = Wav2Vec2ForCTC.from_pretrained(str(W / 'asr')).to(dev).eval()
vocab = json.loads((W / 'asr/vocab.json').read_text())
names = {
    v: k
    for k, v in vocab.items()
}
sr, x = wavfile.read(W / 'vocal.wav')
x = x.astype('float32') / 32768
duration = len(x) / sr
count = round(duration * 50) + 1
post = np.zeros((count, len(vocab)), dtype=np.float32)
n = np.zeros(count)
with torch.inference_mode():
    for sec in range(0, int(np.ceil(duration)), 14):
        a = max(0, sec - 1)
        b = min(len(x), int((sec + 15) * sr))
        clip = torch.from_numpy(x[a * sr:b]).to(dev)
        clip = (clip - clip.mean()) / (clip.std() + 1e-5)
        out = m(clip[None]).logits[0].float().log_softmax(-1).cpu().numpy()
        keep = np.arange(len(out))
        absolute = np.round((a + .01 + keep * .02) * 50).astype(int)
        mask = (absolute >= sec * 50) & (absolute < (sec + 14) * 50) & (absolute < count)
        post[absolute[mask]] = out[mask]
        n[absolute[mask]] = 1
post[n == 0] = np.log(np.ones(len(vocab)) / len(vocab))
best = post.argmax(1)
txt = ''.join(names[k] for i, k in enumerate(best)
              if k != vocab['<pad>'] and (not i or best[i - 1] != k)).replace('|', ' ')
(W / 'recognized.txt').write_text(txt)
# Align the supplied sung text on a CTC trellis. Retain timings only where the
# acoustic evidence supports the token. Unscripted singing falls back to the mouth cues.
lyr = re.sub(r"[^A-Z' ]", " ", (W / 'words.txt').read_text().upper().replace('\n', ' '))
words = lyr.split()
text = '|'.join(words)
tokens = np.array([vocab[c] for c in text])
S = len(tokens)
blank = vocab['<pad>']
dp = np.full(S + 1, -1.e10)
dp[0] = 0
path = np.zeros((len(post), S + 1), bool)
for i, row in enumerate(post):
    stay = dp + row[blank] * .82
    advance = dp[:-1] + row[tokens]
    go = advance > stay[1:]
    path[i, 1:] = go
    dp = np.r_[stay[0], np.maximum(stay[1:], advance)]
j = S
times = np.zeros(S)
conf = np.zeros(S)
for i in range(len(post) - 1, -1, -1):
    if j and path[i, j]:
        j -= 1
        times[j] = (i + .5) / 50
        conf[j] = np.exp(post[i, tokens[j]])
assert j == 0
tim = json.loads((D / 'Source/timing.json').read_text())
cue = json.loads((D / 'Source/mouth.json').read_text())['mouthCues']
F = len(tim['voice'])
t = np.arange(F) / 24
voice = np.asarray(tim['voice'])
maps = {
    'A': [0, 0, 0, 0, 0],
    'B': [.14, .21, 0, .12, 0],
    'C': [.24, .20, 0, .38, 0],
    'D': [.84, .04, 0, .05, 0],
    'E': [.17, 0, .04, 0, .73],
    'F': [.025, 0, .73, 0, .17],
    'G': [.13, .23, 0, .1, 0],
    'H': [.28, .28, 0, .24, 0],
    'X': [0, 0, 0, 0, 0]
}
cur = np.zeros((F, 5))
for c in cue:
    cur[(t >= c['start']) & (t < c['end'])] = maps[c['value']]
cur = gaussian_filter1d(cur, .71, axis=0)
vowels = {
    'A': [.80, .04, 0, .12, 0],
    'I': [.24, .56, 0, .07, 0],
    'Y': [.09, .64, 0, .17, 0],
    'E': [.27, .18, 0, .50, 0],
    'O': [.22, 0, .06, 0, .66],
    'U': [.13, 0, .60, 0, .19]
}
numer = np.zeros_like(cur)
weights = np.zeros(F)
wi = 0
align = []
for word in words:
    idx = np.arange(wi, wi + len(word))
    wi += len(word) + 1
    align.append([
        word,
        round(times[idx[0]], 2),
        round(times[idx[-1]], 2),
        round(float(conf[idx].mean()), 3)
    ])
    for k in idx:
        ch = text[k]
        if ch not in vowels or conf[k] < .05: continue
        before = times[k - 1] if k else 0
        after = times[k + 1] if k < S - 1 else duration
        width1 = np.clip((times[k] - before) * .54, .045, .26)
        width2 = np.clip((after - times[k]) * .80, .07, .52)
        dt = t - times[k]
        w = np.exp(-.5 *
                   (dt / np.where(dt < 0, width1, width2))**2) * float(np.clip(conf[k] * 2, .25, 1))
        numer += w[:, None] * np.asarray(vowels[ch])
        weights += w
mix = np.clip(weights, 0, .74)
cur = cur * (1 - mix[:, None]) + numer / np.maximum(.001, weights[:, None]) * mix[:, None]
cur[:, 0] += voice * .13
cur *= np.clip((voice - .14) / .58, 0, 1)[:, None] * (.60 + .45 * voice[:, None])
# Enforce labial closures as they occur on both timing analyses.
for k, ch in enumerate(text):
    if ch in 'MBP' and conf[k] > .25:
        cur *= 1 - (.83 * np.exp(-.5 * ((t - times[k]) / .038)**2))[:, None]
cur = np.clip(cur, 0, 1)
shapes = {f'Fcl_MTH_{c}': cur[:, i] for i, c in enumerate('AIUEO')}
rng = np.random.default_rng(492)
blink = np.zeros(F)
at = .9
while at < duration:
    dt = t - at
    b = np.where(dt < 0, np.exp(-.5 * (dt / .035)**2), np.exp(-.5 * (dt / .065)**2))
    blink = np.maximum(blink, b)
    at += float(rng.uniform(2.4, 5.9))
shapes['Fcl_EYE_Close'] = blink
shapes['Fcl_BRW_Sorrow'] = .06 + .15 * gaussian_filter1d(voice, 14) * (1 + np.sin(t * .32)) * .5


# Bounded linear interpolation error; smaller curves are easier to edit in Unreal.
def simplify(y, err=.012):
    keep = {0, len(y) - 1}
    stack = [(0, len(y) - 1)]
    while stack:
        a, b = stack.pop()
        if b - a < 2: continue
        actual = y[a + 1:b]
        delta = abs(actual - np.linspace(y[a], y[b], b - a + 1)[1:-1])
        k = int(delta.argmax())
        if delta[k] > err:
            i = a + k + 1
            keep.add(i)
            stack.extend([(a, i), (i, b)])
    ii = np.array(sorted(keep))
    return [np.round(t[ii], 5).tolist(), np.round(y[ii], 4).tolist()]


(D / 'Source/face_curves.json').write_text(
    json.dumps({
        k: simplify(val)
        for k, val in shapes.items()
    }, separators=(',', ':')))
(D / 'Source/word_times.json').write_text(json.dumps(align, separators=(',', ':')))
print('LYRIC_ALIGNMENT', txt[:130], round(float(np.median(conf)), 3), len(words))
