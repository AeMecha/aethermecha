"""Stereo walker contacts timed to the Lock Nine market aisle."""
import numpy as np
from scipy.signal import butter,sosfilt
from runner_exchange_gait import exchange_leg

def exchange_footfalls(start,end):
    rng=np.random.default_rng(390);out=np.zeros(((end-start)*2000,2))
    for side,pan in [('Port',-.19),('Starboard',.19)]:
        for f in range(start-12,end):
            if exchange_leg(f-1,side,145)['swing']<=0 or exchange_leg(f,side,145)['swing']>0:continue
            t=np.arange(19200)/48000.;r=rng.standard_normal(len(t))
            noise=sosfilt(butter(2,(230,2400),btype='bandpass',fs=48000,output='sos'),r)
            envelope=(1-np.exp(-t*650))*(.10*np.sin(2*np.pi*(62*t+1.5*(1-np.exp(-t*15))))*np.exp(-t*18)+noise*.15*np.exp(-t*12))
            local=(f-start)*2000;a=max(0,-local);k=max(0,local);n=min(len(t)-a,len(out)-k)
            if n>0:out[k:k+n]+=envelope[a:a+n,None]*np.asarray((1-pan,1+pan))
    return out
