"""Mix the drink order against the playing concert without shifting a sample of the song."""
from pathlib import Path
from array import array
from bisect import bisect_right
from math import tanh
import wave
SOURCE=Path(__file__).resolve().parents[1]/'Source'
from bar_timing import FIRST,LENGTH,RYDER,KIKI,ICE,POUR,GLIDE,DUCK,VOICE_TRIM
SAMPLES_PER_FRAME=2000
GAINS=DUCK
def stem(name,channels):
    with wave.open(str(SOURCE/(name+'.wav')),'rb') as fp:
        assert (fp.getnchannels(),fp.getsampwidth(),fp.getframerate())==(channels,2,48000)
        a=array('h');a.frombytes(fp.readframes(fp.getnframes()));return a
def mono(name):return stem(name,1)
def dress(bed):
    assert len(bed)==LENGTH*SAMPLES_PER_FRAME*2
    order=stem('Ryder_AtTheBar',2);pour=mono('Cordial_over_ice');glide=mono('Glass_on_rail');reply=mono('KiKi_Reply');ice=mono('Ice_on_brass');out=array('h',bed)
    frames=[f for f,_ in GAINS]
    for i in range(len(bed)//2):
        fr=i/SAMPLES_PER_FRAME
        j=min(len(frames)-2,max(0,bisect_right(frames,fr)-1));f,a=GAINS[j];e,b=GAINS[j+1]
        v=min(1.,(fr-f)/(e-f));gain=a+(b-a)*v
        voice=i-RYDER*SAMPLES_PER_FRAME;kiki=i-KIKI*SAMPLES_PER_FRAME;clink=i-ICE*SAMPLES_PER_FRAME
        pouring=i-POUR*SAMPLES_PER_FRAME;sliding=i-GLIDE*SAMPLES_PER_FRAME
        for ch in (0,1):
            z=bed[i*2+ch]*gain
            if 0<=voice<len(order)//2:z+=order[2*voice+ch]*VOICE_TRIM
            if 0<=pouring<len(pour):z+=pour[pouring]*(.83 if ch==0 else .77)
            if 0<=sliding<len(glide):z+=glide[sliding]*(.85 if ch==0 else .92)
            if 0<=kiki<len(reply):z+=reply[kiki]*1.38*VOICE_TRIM*(1. if ch==0 else .96)
            if 0<=clink<len(ice):z+=ice[clink]*(.72 if ch==0 else .63)
            if abs(z)>29000:z=(1 if z>0 else -1)*(29000+3100*tanh((abs(z)-29000)/3100))
            out[2*i+ch]=round(z)
    return out
def apply_at(samples,first):
    lo=first*SAMPLES_PER_FRAME*2;hi=lo+LENGTH*SAMPLES_PER_FRAME*2
    samples[lo:hi]=dress(samples[lo:hi]);return samples
