"""Sample the isolated recognition line and its phoneme alignment at 24 fps."""
from pathlib import Path
import json
import subprocess

import numpy as np
from scipy.signal import butter, sosfilt

source = Path(__file__).resolve().parents[1] / 'Source'
alignment = json.loads((source / 'Crimstalker_Mouth.json').read_text())
cues = alignment['mouthCues']
voice = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', str(source / alignment['metadata']['soundFile']),
                                 '-ac', '1', '-ar', '24000', '-f', 'f32le', '-'])
speech = sosfilt(butter(3, [130, 3800], fs=24000, btype='bandpass', output='sos'), np.frombuffer(voice, '<f4'))
frames = np.arange(301)
rms = []
for fr in frames:
    centre = fr * 1000 + 340
    segment = speech[max(0, centre-600):centre+600]
    rms.append(np.sqrt(np.mean(segment**2)) if len(segment) else 0.)
level = np.clip((np.array(rms) / np.percentile(rms[:210], 90) - .018) / .982, 0, 1)**.52
# A, I, U, E, O on the VRoid. Rhubarb A is a lip closure.
shapes = dict(X=[0]*5, A=[0]*5, B=[.19,.48,0,.12,0], C=[.48,.12,0,.54,0],
              D=[.98,0,0,.02,.065], E=[.14,0,.04,0,.91], F=[.11,0,.81,0,.17],
              G=[.13,.33,0,.25,0], H=[.27,.29,0,.12,0])
def shape_at(t):
    return np.array(next((shapes[c['value']] for c in cues if c['start'] <= t < c['end']), shapes['X']))
keys = []
for frame, amplitude in zip(frames, level):
    t = frame / 24.
    blend = .15*shape_at(t-.014) + .64*shape_at(t+.014) + .21*shape_at(t+.039)
    keys.append(blend*(.30+.70*amplitude)*min(1.,amplitude/.13))
out = {'fps':24, 'targets':list('AIUEO'), 'weights':np.round(keys,5).tolist()}
(source/'RecognitionVisemes.json').write_text(json.dumps(out,separators=(',',':')))
