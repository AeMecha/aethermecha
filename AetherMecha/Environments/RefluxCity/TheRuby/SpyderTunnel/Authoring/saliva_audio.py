"""Extend the quiet after Spyder's line for the 64-frame saliva insert at hunt frame 820."""
from pathlib import Path
import numpy as np
from scipy.io import wavfile
import subprocess

def build(src):
    for name,extra in [('Air',0),('Dread',31)]:
        path=src/('Hunt_'+name+'.wav')
        rate,bed=wavfile.read(path)
        if len(bed)==(964+extra)*2000:continue
        assert rate==48000 and len(bed)==(900+extra)*2000
        cut=(820+extra)*2000;n=64*2000
        t=np.linspace(0,1,n)[:,None];t=t*t*(3-2*t)
        bridge=((1-t)*bed[cut:cut+n]+t*bed[cut-n:cut]).round().astype(bed.dtype)
        wavfile.write(path,rate,np.concatenate((bed[:cut],bridge,bed[cut:])))
    raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(src/'LIQMvmt-Short,_wet,_slimy_sq-Elevenlabs.mp3'),'-ac','2','-ar','48000','-f','f32le','-'])
    x=np.frombuffer(raw,'<f4').reshape(-1,2).copy()
    x*=.26/np.abs(x).max()
    x[:144]*=np.linspace(0,1,144)[:,None]
    x[-1200:]*=np.linspace(1,0,1200)[:,None]
    wavfile.write(src/'Hunt_Saliva.wav',48000,(x*32767).round().astype('<i2'))

if __name__=='__main__':build(Path(__file__).resolve().parents[1]/'Source')
