"""Mix the sourced score, alternating runner contact, horde splashes, and two distant calls."""
from pathlib import Path
import json,subprocess,math,sys
import numpy as np
from scipy.io.wavfile import read,write
from scipy.signal import butter,sosfilt,iirpeak,lfilter
from pursuit_route import N,FPS,path
from pursuit_stage import pack,camera,SHOTS
src=Path(__file__).resolve().parents[1]/'Source'
def ff(*args):subprocess.run(['ffmpeg','-loglevel','error','-y',*map(str,args)],check=True)
dur=N/FPS
rate=48000;steps=np.zeros((int(dur*rate),2));rng=np.random.default_rng(194);ride=json.loads((src/'Ride.json').read_text());t=np.arange(int(rate*.78))/rate
footfalls_only='--footfalls-only' in sys.argv
if not footfalls_only:
    ff('-i',src/'Alien World FX.mp3','-t',dur,'-ar',48000,'-ac',2,'-af',f'volume=-1.8dB,afade=t=in:st=0:d=0.32,afade=t=out:st={dur-1.85}:d=1.85',src/'Runner_Music.wav')
    # Open on the attack of a later phrase of the same cue. The crossfade returns
    # to the original timeline at the first pack reveal.
    _,score_pcm=read(src/'Runner_Music.wav');score=score_pcm.astype('float64')/32768
    pickup_start=round(21.90*rate);pickup_end=round(5.42*rate);fade=round(.20*rate)
    pickup=score[pickup_start:pickup_start+pickup_end].copy()
    pickup*=np.minimum(1,np.arange(len(pickup))/360)[:,None]
    a=np.linspace(0,math.pi/2,fade)[:,None]
    pickup[-fade:]=pickup[-fade:]*np.cos(a)+score[pickup_end-fade:pickup_end]*np.sin(a)
    score[:pickup_end]=pickup
    write(src/'Runner_Music.wav',rate,np.rint(np.clip(score,-.9999,.9999)*32768).astype('int16'))
bp=butter(2,[420,4100],fs=rate,btype='bandpass',output='sos');low=butter(2,[105,760],fs=rate,btype='bandpass',output='sos')
def place(at,wav,p):
 i=round(at*rate);l=min(len(wav),len(steps)-i)
 if l>0 and i>=0:steps[i:i+l]+=wav[:l,None]*np.array([1-p,1+p])
for side,pan in [('Port',-.22),('Starboard',.22)]:
    for i in range(1,N):
        if ride[i-1]['feet'][side]['swing']<=0 or ride[i]['feet'][side]['swing']>0:continue
        n=rng.standard_normal(len(t))
        wash=sosfilt(bp,n)*(.072*np.exp(-t*23)+.055*(1-np.exp(-t*51))*np.exp(-t*8))
        strike=(np.sin(2*np.pi*(67*t+1.35*(1-np.exp(-t*17))))*.090*np.exp(-t*22)+sosfilt(low,n)*np.exp(-t*12)*.16+wash)*np.minimum(t*850,1)
        place(i/FPS,strike,pan);place(i/FPS+.087,strike*.15,-pan)
        if i>127:
            place(i/FPS+.182+.014*rng.random(),wash*.39,-pan*1.75)
growl=src.parents[1]/'SpyderTunnel/Source/Hunt_Growl.wav'
if growl.exists():
    mono=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(growl),'-ar','48000','-ac','1','-f','f32le','-']),'<f4')
    voiced=np.where(abs(mono)>.075*abs(mono).max())[0]
    if len(voiced):
        first=max(0,voiced[0]-rate//12);cry=mono[first:first+rate*2];cry=cry/(abs(cry).max()+1e-10)
        cry=sosfilt(butter(2,[85,1300],fs=rate,btype='bandpass',output='sos'),cry)*np.minimum(1,np.arange(len(cry))/2400)*np.minimum(1,np.arange(len(cry))[::-1]/7600)
        for at,amp,p in [(5.50,.072,-.28),(21.98,.13,.20),(35.98,.078,-.13)]:place(at,cry*amp,p);place(at+.17,cry*amp*.24,-p)
steps*=np.minimum(1,np.arange(len(steps))[::-1]/(rate*.96))[:,None]
write(src/'Runner_Footfalls.wav',rate,(np.clip(steps,-1,1)*32767).astype('int16'))
if footfalls_only:
    ff('-i',src/'Runner_Music.wav','-i',src/'Runner_Footfalls.wav','-i',src/'Runner_Horde.wav','-filter_complex','amix=inputs=3:normalize=0',src/'Runner_Mix.wav')
    sys.exit(0)
# Retain the stereo source. Its four overlapping calls approach from different
# ranks; the active camera determines distance filtering, width and bearing.
source=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(src/'Horde_Approach.mp3'),'-ar',str(rate),'-ac','2','-f','f32le','-']),'<f4').reshape(-1,2)
near=sosfilt(butter(2,[100,6500],fs=rate,btype='bandpass',output='sos'),source,axis=0)
far=sosfilt(butter(2,[145,1120],fs=rate,btype='bandpass',output='sos'),source,axis=0)
crowd=np.zeros_like(steps);samples=np.arange(len(crowd))/rate
for start,rank,gain,flip in [(0.25,2,.79,False),(10.10,1,.85,True),(18.94,0,1.0,False),(28.81,1,1.0,True)]:
    depths=[];bearings=[]
    for f in range(N):
        lo=next(lo for lo,hi,*_ in SHOTS if lo<=f<hi)
        eye,at,_=camera(lo,f,ride[f]['center']);direction=np.subtract(at[:2],eye[:2]);right=np.array([-direction[1],direction[0]])/max(1,np.linalg.norm(direction))
        (xx,yy,_),_,_,_=pack(rank,f/FPS);delta=np.subtract((xx,yy,85),eye);d=np.linalg.norm(delta)
        depths.append(np.clip(1-(d-155)/1260,.065,1));bearings.append(np.clip((delta[:2]@right)/max(1,d)*.55,-.42,.42))
    i=round(start*rate);length=min(len(source),len(crowd)-i);times=samples[i:i+length]
    def interp(values):
        window=np.hanning(17);v=np.convolve(np.pad(values,(8,8),mode='edge'),window/window.sum(),mode='valid');return np.interp(times,np.arange(N)/FPS,v)
    depth=interp(depths);pan=interp(bearings)
    entrance=np.interp(times,[0,2,5.4,12,25,38,40.50],[.18,.35,.76,.91,1,1,0.])
    level=gain*(.16+.44*depth)*entrance
    clarity=(.12+.79*depth)[:,None];pair=far[:length]*(1-clarity)+near[:length]*clarity
    if flip:pair=pair[:,::-1]
    mid=pair.mean(axis=1);side=(pair[:,0]-pair[:,1])*(.18+.30*depth)
    direct=np.stack([mid+side,mid-side],axis=1)*level[:,None]*np.sqrt(np.stack([1-pan,1+pan],axis=1))
    crowd[i:i+length]+=direct
    for delay,amount in ((.073,.19),(.149,.096),(.247,.045)):
        idx=i+round(delay*rate);l=min(length,len(crowd)-idx)
        if l>0:crowd[idx:idx+l]+=sosfilt(butter(1,1690,fs=rate,btype='lowpass',output='sos'),direct[:l,::-1],axis=0)*amount
# The pack is already within earshot at the cut from black. Use the body
# of the supplied call, with a short envelope across the first camera change.
entry=min(round(3.9*rate),len(near)-round(4.05*rate));length=round(3.55*rate)
clock=np.arange(length)/rate;env=.68*np.minimum(1,clock/.020)*np.clip((3.55-clock)/1.55,0,1)
crowd[:length]+=near[entry:entry+length]*env[:,None]*[1.04,.91]
# Echo the pipe from the earlier encounter. The scrape begins exactly when
# the left pack member's blade meets the pipe and sustains through the slide.
from pursuit_route import SCRAPE_FRAME
hz,original=read(src.parents[1]/'SpyderTunnel/Source/Sump_PipeTick.wav')
assert hz==rate
clang=original.astype('float64')/32768.
clang=clang[:,1] if clang.ndim==2 else clang
f=SCRAPE_FRAME*2000;length=round(.58*rate);q=np.arange(length)/rate
grain=np.random.default_rng(547).standard_normal(length)
scrape=np.zeros(length)
for frequency,quality,amplitude in [(880,13,.4),(1480,22,.34),(2420,18,.19)]:
    b,a=iirpeak(frequency,quality,fs=rate);scrape+=amplitude*lfilter(b,a,grain)
scrape*=np.minimum(1,q/.026)*np.clip((.54-q)/.18,0,1)*(.65+.35*np.sin(74*q+16*q*q)**2)
dry=np.zeros(len(clang));dry+=clang*.61;dry[:length]+=scrape*.39
# World-left pipe is just left of frame centre in the look-back shot.
for delay,gains in [(0,[1.,.72]),(.078,[.12,.24]),(.16,[.10,.06])]:
    k=f+round(delay*rate);crowd[k:k+len(dry)]+=dry[:,None]*gains
crowd*=np.clip((dur-samples)/.85,0,1)[:,None]
write(src/'Runner_Horde.wav',rate,(np.clip(crowd,-1,1)*32767).astype('int16'))
ff('-i',src/'Runner_Music.wav','-i',src/'Runner_Footfalls.wav','-i',src/'Runner_Horde.wav','-filter_complex','amix=inputs=3:normalize=0',src/'Runner_Mix.wav')
