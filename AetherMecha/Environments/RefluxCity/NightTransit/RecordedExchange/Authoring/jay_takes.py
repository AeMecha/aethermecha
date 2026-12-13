"""Lay the six Jay pickups onto the approved dialogue clock (seconds at 48 kHz)."""
from pathlib import Path
import subprocess
import numpy as np

rate = 48000
takes = Path(__file__).resolve().parents[5] / 'Audio/NightTransit'
# Source in/out and corresponding performance in/out, measured against the camera edit.
phrases = (
    ((.22,1.51,.08,1.37), (2.26,3.29,1.99,3.02), (4.95,6.235,3.43,4.79)),
    ((.32,1.02,6.70,7.24), (1.05,2.27,7.24,8.20), (2.51,3.216,8.27,9.005)),
    ((.59,1.15,10.99,11.55), (1.15,3.30,11.81,13.87)),
    ((.44,4.14,19.20,22.85), (4.70,6.629,23.02,24.91)),
    ((.48,1.54,28.84,29.92), (2.12,3.17,30.12,31.17), (3.70,6.23,31.49,34.11)),
    ((.36,1.44,43.72,44.66), (1.44,3.286,44.66,46.29)),
)

def pickups(original, boundaries):
    result = original.copy()
    for index, edits in enumerate(phrases):
        source = takes / f'jay_train_{index+1}.ogg'
        raw = subprocess.check_output(['ffmpeg','-v','error','-i',str(source),'-ar',str(rate),
                                       '-ac','1','-af','highpass=f=70','-f','f32le','-'])
        voice = np.frombuffer(raw,'<f4')
        lo = round(rate*boundaries[2*index])
        hi = round(rate*boundaries[2*index+1]) if 2*index+1<len(boundaries) else len(result)
        mono = np.zeros(hi-lo)
        for a,b,c,d in edits:
            segment = voice[round(rate*a):round(rate*b)]
            length = min(round(rate*d),hi)-round(rate*c)
            if len(segment)>length:
                # Rubber Band retains pitch and the full final consonant in shorter picture slots.
                stretched = subprocess.check_output(['ffmpeg','-v','error','-f','f32le','-ar',str(rate),
                    '-ac','1','-i','-','-af',f'rubberband=tempo={len(segment)/length:.9f}',
                    '-f','f32le','-'],input=segment.tobytes())
                segment = np.frombuffer(stretched,'<f4')
            segment = segment[:length].copy()
            edge = min(288,len(segment)//2)
            ramp = np.sin(np.linspace(0,np.pi/2,edge))**2
            segment[:edge] *= ramp
            segment[-edge:] *= ramp[::-1]
            offset = round(rate*c)-lo
            mono[offset:offset+len(segment)] = segment
        def level(x):
            blocks = x[:len(x)//960*960].reshape(-1,960)
            return np.percentile(np.sqrt(np.mean(blocks*blocks,axis=1)),80)
        mono *= level(original[lo:hi].mean(axis=1))/level(mono)
        # Match the soft overload of the original close microphone while retaining consonants.
        ceiling = .80
        threshold = .38
        magnitude = np.abs(mono)
        peaks = magnitude > threshold
        mono[peaks] = np.sign(mono[peaks]) * (threshold+(ceiling-threshold)*np.tanh(
            (magnitude[peaks]-threshold)/(ceiling-threshold)))
        stereo = mono[:,None]*np.sqrt([1-.083,1+.083])
        for channel,delay in enumerate((769,1049)):
            stereo[delay:,channel] += .038*mono[:-delay]
        result[lo:hi] = stereo
    return result
