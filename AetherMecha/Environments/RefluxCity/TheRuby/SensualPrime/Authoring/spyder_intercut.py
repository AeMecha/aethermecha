"""Two underworks cuts, expressed in frames on the native club timeline."""
from pathlib import Path
import wave
from array import array
import math
WINDOWS=((3133,3291,0),(4278,4614,158))
HUNT_FRAMES=964
HUNT_INSERT=WINDOWS[-1][1]
HUNT_SOURCE=494
def make_body(work,start,end,fire,shots,native,tunnel):
    bounds={start,end,*[b for b,e,n in shots if any(r['start']==b for r in fire)],*[r['end'] for r in fire]}
    for b,e,_ in WINDOWS:bounds.update((b,e))
    points=sorted(bounds);items=[]
    for lo,hi in zip(points,points[1:]):
        window=next((w for w in WINDOWS if w[0]<=lo<w[1]),None)
        if window:
            a=window[2]+lo-window[0];items.append(tunnel(work,a,a+hi-lo))
        else:items.append(native(work,lo,hi))
        if hi==HUNT_INSERT:items.append(tunnel(work,HUNT_SOURCE,HUNT_SOURCE+HUNT_FRAMES))
    assert sum(n for _,n in items)==end-start+(HUNT_FRAMES if start<HUNT_INSERT<=end else 0)
    return items

def pcm(path):
    with wave.open(str(path),'rb') as f:
        assert f.getframerate()==48000 and f.getsampwidth()==2 and f.getnchannels()==2
        return array('h',f.readframes(f.getnframes()))

def save_wav(path,samples):
    with wave.open(str(path),'wb') as f:
        f.setparams((2,2,48000,0,'NONE','not compressed'));f.writeframes(samples.tobytes())

def mix_windows(source,stems,join=0,bleed_only=False):
    room=pcm(stems/'Underworks_Ambience.wav');line=pcm(stems/'Sump_DialoguePerspective.wav')
    if not bleed_only:
        tick=pcm(stems/'Sump_PipeTick.wav')
        at=452*4000
        for i,value in enumerate(tick):
            line[at+i]=max(-32768,min(32767,line[at+i]+value))
        opening=pcm(stems/'Hunt_Dread.wav')[:(494-463)*4000]
        for i,value in enumerate(opening):
            line[463*4000+i]=max(-32768,min(32767,line[463*4000+i]+value))
    out=array('h',[0])*len(room) if bleed_only else source
    pole=math.exp(-2*math.pi*290/48000)
    for start,end,off in WINDOWS:
        begin=(join*24+start)*4000;length=(end-start)*2000;dest=(off*4000 if bleed_only else begin)
        prev=[source[begin],source[begin+1]]
        for i in range(length):
            f=max(0.,min(1.,i/(48000*.36),((length-i)/(48000*.54) if end!=HUNT_INSERT else 1.)));f=f*f*(3-2*f)
            for ch in (0,1):
                p=i*2+ch;original=source[begin+p];prev[ch]=prev[ch]*pole+(1-pole)*original
                near=0 if bleed_only else room[off*4000+p]+line[off*4000+p]
                value=original*(1-f)+f*(.125*prev[ch]+near)
                out[dest+p]=int(max(-32735,min(32735,value)))
    return out

def hunt_pcm(stems,club=None):
    air=pcm(stems/'Hunt_Air.wav')
    for name,offset,trim in [('Dread',0,31),('Outline',348,0),('Growl',452,0),('Click',709,0),('Saliva',846,0),('Recognition',600,0)]:
        clip=pcm(stems/('Hunt_'+name+'.wav'))[trim*4000:]
        for n,value in enumerate(clip):
            i=offset*4000+n
            summed=air[i]+value
            assert -32768<=summed<=32767
            air[i]=summed
    # Bring the concert back on its existing downbeat, as a short prelap.
    if club:
        for n,value in enumerate(club):
            t=(n//2)/(len(club)//2-1);weight=t*t*(3-2*t)
            i=len(air)-len(club)+n
            air[i]=round(air[i]*(1-weight)+value*weight)
    else:
        for n in range(7200):
            i=len(air)-7200+n;air[i]=round(air[i]*(1-n/7199))
    return air

def mix_feature(work,joined,stems,join=47):
    out=work/'underworks_mix.wav';raw=pcm(joined)
    idx=(join*24+HUNT_INSERT)*4000;tail=raw[idx-36000:idx]
    original=mix_windows(raw,stems,join)
    save_wav(out,original[:idx]+hunt_pcm(stems,tail)+original[idx:])
    return out
