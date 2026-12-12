"""Two short physical cues against the approved Lock Nine mix."""
from pathlib import Path
import numpy as np
from scipy.io.wavfile import read,write
from scipy.signal import butter,sosfilt
from relief_story_sound import sample

SOURCES=Path(__file__).resolve().parents[1]/'Source/Relief'
def build():
    sr,pcm=read(SOURCES/'LockNine_Standalone.wav')
    assert sr==48000 and pcm.shape==(1705*2000,2)
    mix=pcm.astype('float64')/32768.
    def cue(file,offset,length,frame,gain,band,pan,attack,tail):
        s=sample(SOURCES/file,offset,length).mean(axis=1)
        s=sosfilt(butter(3,band,fs=sr,btype='bandpass',output='sos'),s)
        t=np.arange(len(s))/sr
        s*=np.minimum(1,t/attack)*np.minimum(1,(length-t)/tail)
        s*=gain/max(1e-6,np.abs(s).max())
        i=frame*2000
        for delay,amount in [(0,1.),(.058,.085)]:
            j=i+round(sr*delay);addition=np.outer(s,[np.sqrt(1-pan),np.sqrt(1+pan)])*amount
            # Preserve the programme between the two short cues.
            segment=mix[j:j+len(s)]
            room=np.where(addition>=0,.987-segment,.987+segment)
            segment+=np.sign(addition)*np.minimum(np.abs(addition),np.maximum(0,room))
    cue('OverheadDry.wav',.61,.32,200,.156,(415,4300),.12,.017,.10)
    cue('GLASBrk-glass_cracks-Elevenlabs.mp3',.57,.76,956,.246,(285,7450),-.16,.065,.14)
    out=SOURCES/'LockNine_ContactMix.wav'
    write(out,sr,np.rint(mix*32768.).clip(-32768,32767).astype('<i2'))
    outside=np.ones(len(pcm),dtype=bool)
    outside[200*2000:200*2000+round((.32+.06)*sr)]=False
    outside[956*2000:956*2000+round((.76+.06)*sr)]=False
    assert np.array_equal(pcm[outside],read(out)[1][outside])
    print('Verified scrape and canopy prelap',out)
if __name__=='__main__':build()

