"""Off the Clock. All cuts, dialogue, and contact cues are local to their rehearsal."""

from pathlib import Path
import json, sys
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.io import wavfile
from scipy.signal import resample_poly

root = Path(__file__).resolve().parent
city = root.parents[1]
sys.path[:0] = [
    str(city / "NightTransit/Panorama/Authoring/KiKi"),
    str(root.parent / "Contacts"),
]
from beats import SOUNDS
from audio import scratch, sound
from blocking import parts, clips, cues, split


def soundfiles():
    scratch.mkdir(exist_ok=True, parents=True)
    sr, original = wavfile.read(sound / "Dinner.wav")
    assert sr == 48000
    for key, (_, a, b) in split.items():
        wavfile.write(sound / (key + ".wav"), sr, original[2000 * a : 2000 * b])
    fans = city / "TheRuby/AlOffice/Source/Arrival/RackFans.wav"
    rate, x = wavfile.read(fans)
    x = resample_poly(x.astype(float), 48000, rate, axis=0)
    if x.ndim == 1:
        x = np.c_[x, x]
    for name, count in parts.items():
        # A quiet, continuous room floor across edits. No added score or dialogue.
        room = x[: count * 2000].copy()
        room *= 0.012 / np.sqrt((room**2).mean())
        edge = np.minimum(
            np.linspace(0, count / 24, len(room)), np.linspace(count / 24, 0, len(room))
        )
        room *= np.clip(edge / 0.31, 0, 1)[:, None]
        wavfile.write(sound / ("Room" + name + ".wav"), 48000, np.int16(room * 32767))
        mix = np.zeros_like(room)
        for key, start, vol in cues(name):
            sr, y = wavfile.read(sound / (key + ".wav"))
            assert sr == 48000
            if y.ndim == 1:
                y = np.c_[y, y]
            mix[2000 * start : 2000 * start + len(y)] += vol * y / 32768
        print(name, "peak", abs(mix).max(), "duration", len(mix) / 48000)
        assert abs(mix).max() < 1.0
        wavfile.write(scratch / (name + ".wav"), 48000, np.int16(mix * 32767))


def smooth(v):
    k = np.clip(v, 0, 1)
    return k * k * (3 - 2 * k)


def pulse(t, a, b, c, d):
    return smooth((t - a) / (b - a)) * smooth((d - t) / (d - c))


def bell(t, c, w):
    return np.exp(-(((t - c) / w) ** 2))


phones = json.loads((root / "Phones.json").read_text())
turns = {
    "Work": [2.36, 5.05, 10.41, 14.42, 18.53, 19.63, 22.88, 27.78, 28.88, 32.405],
    "Reaction": [1.0],
    "Dinner": [8.78, 9.62, 12.15, 14.10, 18.53, 20.45, 21.98, 24.16],
}
labels = {
    s: k
    for k, g in {
        "m": "B M P",
        "f": "V F",
        "s": "Z S",
        "sh": "SH CH JH",
        "th": "TH DH",
        "i": "IY Y IH",
        "e": "EY EH",
        "a": "AH HH",
        "ah": "AA AE",
        "ai": "AY AW",
        "er": "ER",
        "r": "R",
        "o": "AO OW OY",
        "w": "W",
        "oo": "UW UH",
        "t": "N T D NG K L G",
    }.items()
    for s in g.split()
}


def lips(part, jay):
    n = parts[part] + 1
    stamps = np.arange(n) / 24
    grid = np.arange(0, stamps[-1] + 0.06, 0.005)
    mouth = np.tile(SOUNDS["_"], (len(grid), 1))
    for key, pos, _ in clips[part]:
        src, a, b = split.get(key, (key, 0, 1e5))
        if src not in phones:
            continue
        for left, right, ph, level in phones[src]:
            if ph == "[SIL]" or not a <= 0.12 * (left + right) < b:
                continue
            if (np.searchsorted(turns[src], (left + right) / 200) % 2 == 1) != (
                jay ^ (src == "Reaction")
            ):
                continue
            x = grid + 0.025 + (a - pos) / 24
            soundkey = labels[ph]
            lo = left / 100
            hi = right / 100
            if soundkey == "m":
                lo = min(lo, hi - 0.059)
            select = (x >= lo) & (x < hi)
            pose = np.array(SOUNDS[soundkey], float)
            if soundkey != "m":
                pose *= np.clip((level + 42) / 23, 0.52, 1.04)
            mouth[select] = pose
            if ph in ["OY", "AY", "AW", "OW", "EY"] and hi - lo > 0.064:
                mouth[select & (x > lo + 0.62 * (hi - lo))] = SOUNDS[
                    "w" if ph in ["AW", "OW"] else "i"
                ]
        for center, length, height in {
            ("Work", False): [(20.1, 0.26, 0.12), (20.95, 0.12, 0.12)],
            ("Work", True): [(10.60, 0.09, 0.08)],
            ("Reaction", False): [(1.25, 0.14, 0.15)],
            ("Dinner", True): [
                (18.70, 0.08, 0.19),
                (18.88, 0.07, 0.16),
                (19.03, 0.07, 0.13),
            ],
            ("Dinner", False): [
                (27.83, 0.08, 0.18),
                (28.06, 0.09, 0.22),
                (28.29, 0.08, 0.12),
            ],
        }.get((src, jay), []):
            if a <= center * 24 < b:
                beat = bell(grid, center + (pos - a) / 24, length)
                mouth[:, 0] = np.maximum(mouth[:, 0], height * beat)
                mouth[:, 5] *= 1 - beat
    co = gaussian_filter1d(mouth, 4.7, axis=0)
    co[:, 5] = np.maximum(co[:, 5], np.where(mouth[:, 5] == 1, 1, 0))
    return np.array([np.interp(stamps, grid, col) for col in co.T])


def face(part, jay, t, smile, brow, blinks):
    a, i, u, e, o, shut, purse, labial = lips(part, jay)
    blink = np.maximum.reduce(
        [pulse(t, x - 0.09, x, x + 0.038, x + 0.18) for x in blinks]
    )
    if part == "Supper" and not jay:
        take = pulse(t, 25.19, 25.55, 25.68, 25.835)
        chew = 0.143 * bell(t, 26.039, 0.114) + 0.097 * bell(t, 26.395, 0.115) + .049*bell(t,26.841,.126)
        a += 0.624 * take + chew
        o += 0.095 * take
        shut *= 1 - pulse(t, 25.19, 25.52, 25.69, 25.805)
        pinch = bell(t, 25.82, 0.078)
        purse += 0.211 * pinch + 0.09 * bell(t, 26.16, 0.082)
        blink = np.maximum(
            blink, 0.68 * bell(t, 25.79, 0.18) + 0.22 * bell(t, 26.64, 0.31)
        )
    # Relax the lip corners during labial contact.
    a,i,u,e,o=[v*(1-shut**2) for v in (a,i,u,e,o)]
    smile=smile*(1-0.38*shut)
    left = smile * 0.89
    right = smile * 0.66
    curves = dict(
        MTH_A=a,
        MTH_I=i,
        MTH_U=u,
        MTH_E=e,
        MTH_O=o,
        MTH_Close=shut,
        MTH_Up=0 * t,
        Act_Purse=purse,
        Act_Press=shut * 0.74,
        Act_Labial=labial,
        Act_Jaw=np.minimum(1, 1.62 * (a + o) + 0.67 * e + 0.32 * u),
        Act_CornerL=left,
        Act_CornerR=right,
        Act_CheekL=left * 0.74,
        Act_CheekR=right * 0.74,
        Act_ArchL=brow,
        Act_ArchR=0.65 * brow + 0.07,
        BRW_Fun=0.13 + 0.29 * smile,
        BRW_Sorrow=0 * t + (0.045 if jay else 0.09),
        EYE_Close=0.035 + 0.965 * blink,
        EYE_Fun=0.56 * smile * (1 - blink),
    )
    if part == "Supper" and not jay:
        curves["Act_CheekR"] += 1.38 * np.interp(t-.045,t,chew) + 0.109 * pinch
        curves["Act_CheekL"] += .56*np.interp(t-.069,t,chew)
        curves["Act_CornerR"] += 0.11 * bell(t, 26.84, 0.41)
        curves["Act_Press"] += 0.17 * pinch
    return {k: v.clip(0, 1).round(5).tolist() for k, v in curves.items()}


if __name__ == "__main__":
    soundfiles()
