"""Animate the five native mouth shapes from the isolated singing, on the film clock."""
from pathlib import Path
import json
import numpy as np
from scipy.io import wavfile
from scipy.ndimage import gaussian_filter1d,percentile_filter
from geography import ROOT,NW,N

def clip(x):return np.clip(x,0.,1.)
def smooth(a,b,x):
    v=clip((x-a)/(b-a))
    return v*v*(3.-2.*v)
def strength(x,lo,hi):return smooth(lo,hi,x)
def vowel(phone):
    if phone.startswith(('aɪ','ai','aʊ','au')):return [.66,.09,.04,.14,.07]
    if phone.startswith(('eɪ','ei','ɛ','e','æ','ɜ')):return [.17,.10,0,.72,.01]
    if phone.startswith(('i','ɪ','j','y','ɨ')):return [.04,.86,0,.10,0]
    if phone.startswith(('u','w','ʊ','ɯ','ʉ')):return [.02,0,.86,0,.12]
    if phone.startswith(('o','ɔ','ɒ','œ','ø','ɵ')):return [.12,0,.08,0,.80]
    if phone.startswith(('a','ɑ','ʌ','ɐ','ä')):return [.82,.04,.01,.08,.05]
    if phone.startswith(('ə','ɚ')):return [.38,.10,.04,.26,.22]
    return None

def performance():
    sr,raw=wavfile.read(Path.home()/'.cache/aethermecha/nightwood/vocal.wav')
    assert sr==16000
    samples=raw.astype('f4')/32768
    t=np.arange(N)/24
    n=1024
    idx=np.rint((t+.018)*sr).astype(int)
    seg=np.take(np.pad(samples,(n//2,n)),idx[:,None]+np.arange(n))
    mag=np.abs(np.fft.rfft(seg*np.hanning(n),n=2048))**2
    freq=np.fft.rfftfreq(2048,1/sr)
    def band(lo,hi):return 10*np.log10(mag[:,(freq>=lo)&(freq<hi)].sum(1)+1.e-12)
    level=20*np.log10(np.sqrt(np.mean(seg**2,axis=1))+1.e-7)
    floor=band(400,1150)
    front=smooth(-18,2,gaussian_filter1d(band(1750,3300)-floor,.95))
    opened=smooth(-13,5,gaussian_filter1d(band(780,1480)-band(220,780),.88))
    rounded=1-front
    acoustic=np.stack((.21+.44*opened,.10+.64*front*(1-.48*opened),
                       .04+.31*rounded*(1-opened),.08+.27*front*opened,
                       .08+.37*rounded*(1-.5*opened)),axis=1)
    acoustic/=acoustic.sum(1)[:,None]
    prior=json.loads((NW/'Source/face_curves.json').read_text())
    prior=np.stack([np.interp(t,*prior['Fcl_MTH_'+s]) for s in 'AIUEO'],axis=1)
    prior/=np.maximum(.22,prior.sum(1))[:,None]
    family=.64*acoustic+.36*prior
    tones=np.zeros((N,5));strengths=np.zeros(N)
    closure=np.zeros(N);contact=np.zeros(N)
    for at,symbol,p in json.loads((ROOT/'Source/vocal_phones.json').read_text()):
        if p<.08:continue
        shape=vowel(symbol)
        if shape is not None:
            width=.15+.08*p
            env=np.exp(-.5*((t-(at+.025))/width)**2)*p
            tones+=env[:,None]*shape;strengths+=env
        elif symbol.startswith(('m','b','p','β')):
            env=np.exp(-.5*((t-(at-.019))/.043)**2)
            closure=np.maximum(closure,env*(.67+.32*p))
        elif symbol.startswith(('s','z','ʃ','ʒ','t','d','f','v','θ','ð','n','l')):
            env=np.exp(-.5*((t-(at-.012))/.046)**2)
            contact=np.maximum(contact,env*(.40+.55*p))
    blend=np.minimum(.92,strengths*1.45)[:,None]
    shape=(1-blend)*family+blend*tones/np.maximum(strengths,1.e-8)[:,None]
    # A long inferred closure on a sustained soprano cannot close the mouth indefinitely.
    for c in json.loads((NW/'Source/mouth.json').read_text())['mouthCues']:
        if c['value']!='A' or c['end']-c['start']>.24:continue
        mid=.5*(c['start']+c['end'])
        env=np.exp(-.5*((t-mid)/max(.033,(c['end']-c['start'])*.39))**2)
        closure=np.maximum(closure,.72*env)
    # Pronunciation, relative syllable stress and actual voiced energy have separate jobs.
    # Decaying room/reverb tails should release the jaw even when still pitched.
    local_peak=percentile_filter(level,88,size=29,mode='nearest')
    attack=strength(gaussian_filter1d(level,.75)-local_peak,-15,1)
    force=strength(gaussian_filter1d(level,.84),-43,-12)
    gate=strength(level,-47,-30)
    amp=gate*(.075+.98*force)*(.34+.66*attack)
    from sung_frames import frame_shapes
    phones,mass,seal,teeth,silence=frame_shapes(t)
    agree=np.minimum(.80,.89*mass)[:,None]
    shape=(1-agree)*shape+agree*phones
    closure=np.maximum(closure,smooth(.18,.9,seal)*.99)
    contact=np.maximum(contact,smooth(.18,.82,teeth)*.86)
    # Confident quiet frames release the lips; a high-energy sustained note can override SIL.
    amp*=1-.88*smooth(.52,.96,silence)*(1-smooth(-38,-22,level))
    narrow=np.array([.02,.21,.025,.095,.015])
    shape=shape*(1-contact[:,None])+narrow*contact[:,None]
    out=shape*amp[:,None]*(1-closure[:,None])
    out=gaussian_filter1d(out,.42,axis=0,mode='nearest')
    out=np.clip(out,0,1)
    assert np.isfinite(out).all()
    print('5s max/min native shapes',np.ptp(out[109*24:114*24],axis=0).round(3))
    print('Vocal energy dB',np.percentile(level,[5,25,50,75,95]))
    (ROOT/'Source/sung_vowels.json').write_text(json.dumps({k:out[:,j].round(5).tolist() for j,k in enumerate('AIUEO')},separators=(',',':')))
if __name__=='__main__':performance()
