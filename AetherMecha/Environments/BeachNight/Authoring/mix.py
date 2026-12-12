"""Stereo swash and coastal wind. The music stem starts at the sequence's launch marker."""
from pathlib import Path
import numpy as np
from scipy import signal
from scipy.io import wavfile
import subprocess
D=Path(__file__).resolve().parents[1]/'Source'
sr=48000; duration=88; n=sr*duration
r=np.random.default_rng(8725);t=np.arange(n)/sr
def normalized(a):
    return a/np.sqrt(np.mean(a*a))
def band(lo,hi):
    noise=r.standard_normal(n)
    return normalized(signal.sosfilt(signal.butter(3,[lo,hi],btype='bandpass',fs=sr,output='sos'),noise))
def swash(offset):
    # Incoming sets use the same broad offshore clock as the shoreline shader.
    phase=.84*t+offset+.34*np.sin(t*.33+offset)
    return (.5+.5*np.cos(phase))**2.5*(.64+.32*(.5+.5*np.sin(t*.23+offset)))
def bed(offset):
    e=swash(offset);h=swash(offset-.83)
    modulation=np.interp(t,np.arange(0,duration+1,.07),r.uniform(.61,1.29,len(np.arange(0,duration+1,.07))))
    return .027*band(43,270)*(.52+1.03*e)+.043*band(200,1530)*(.26+.85*e)+.030*band(900,5900)*(.12+1.15*h)*modulation+.006*band(140,780)*(.7+.25*np.sin(t*.49))
common=bed(.15); ambient=np.stack([.63*common+.63*bed(-.43),.63*common+.63*bed(.64)],axis=1)
song=Path('/home/jasonr/Music/AetherMecha/strangeWorld.mp3')
raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(song),'-map','0:a:0','-t',str(duration-44),'-ac','2','-ar',str(sr),'-f','f32le','pipe:1'])
music=np.frombuffer(raw,'<f4').reshape(-1,2)
lead=np.arange(len(music))/sr
gain=np.sin(.5*np.pi*np.clip(lead/4.8,0,1))**2
endgain=np.sin(.5*np.pi*np.minimum(1,np.maximum(0,(duration-44-lead)/4.5)))**2
music=music*gain[:,None]*endgain[:,None]*.62
ambient*= (.73*(1-.28*np.clip((t-44)/6,0,1))*np.minimum(1,t/.8)*(.5+.5*np.cos(np.pi*np.clip((t-48.)/8.,0,1))))[:,None]
def save(name,a):wavfile.write(D/(name+'.wav'),sr,np.int16(np.clip(a,-1,1)*32767))
save('SW_StrandAndBreeze',ambient);save('SW_StrangeWorld_Entrance',music)
ambient[44*sr:44*sr+len(music)]+=music
save('BeachNight_Master',ambient)
