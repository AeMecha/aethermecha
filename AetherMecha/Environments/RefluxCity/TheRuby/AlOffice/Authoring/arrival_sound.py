"""Mix the low ventilation hum and the club track heard down the open service corridor."""
from pathlib import Path
import subprocess
from office_picture_edit import write_doorway_ambience
import numpy as np
from scipy import signal
from scipy.io import wavfile
S=Path(__file__).resolve().parents[1]/'Source/Arrival'
rng=np.random.default_rng(4291);sr=48000;n=52*sr;t=np.arange(n)/sr
def env(points):return np.interp(t,*np.array(points).T)
def band(x,freq,mode):return signal.sosfilt(signal.butter(3,freq,btype=mode,fs=sr,output='sos'),x)
def rms(x):return x/np.sqrt(np.mean(x*x))
def wave(name,x):
    assert np.max(np.abs(x))<.96,name
    wavfile.write(S/(name+'.wav'),sr,np.rint(x*32767).astype('<i2'))
fade=env([(0,0),(.15,1),(51.38,1),(52,0)])
noise=rng.normal(size=n);wind=rms(band(noise,[110,630],'bandpass'))
rotor=.41*np.sin(2*np.pi*58.85*t)+.20*np.sin(2*np.pi*118.6*t+.4*np.sin(.78*t))+.11*np.sin(2*np.pi*234*t+.9*np.sin(.62*t))
rack=rms(rotor+.11*wind)
rack*=env([(0,.040),(4,.045),(8,.029),(12,.011),(13,.006),(31.52,.006),(32.45,.003),(33.2,0),(52,0)])*fade
# Leave space for the low first word, including the pause in Jay's delivery.
rack*=env([(0,1),(2.41,1),(2.61,.58),(4.70,.58),(5.29,.34),(5.90,.34),(6.70,.78),(7.22,1),(52,1)])
wave('RackFans',rack)
source=Path.home()/'Music/AetherMecha/TheRuby_1.mp3'
v=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-ss','43','-i',str(source),'-t','52','-ar','48000','-ac','2','-f','f32le','-']),'<f4').reshape(-1,2)
assert len(v)==n
# A complementary, phase-aligned crossover opens toward the threshold.
# Once inside, use the full-band stereo track directly, including at Unit 04.
whole=rms(v)
low=signal.sosfiltfilt(signal.butter(3,370,'lowpass',fs=sr,output='sos'),whole,axis=0)
def smooth_env(points):
    from scipy.interpolate import PchipInterpolator
    seconds,levels=np.array(points).T
    return PchipInterpolator(seconds,levels)(np.clip(t,seconds[0],seconds[-1]))
width=smooth_env([(0,.02),(31,.03),(32.7,.05),(34.8,.11),(37.4,.24),
                  (39.3,.48),(39.83,.57),(40.045,.64),(40.165,1),(52,1)])
dry=low+(whole-low)*width[:,None]
gain=smooth_env([(0,.002),(11,.005),(30.85,.005),(31.65,.011),(32.7,.025),(35,.049),
                 (37.5,.079),(39.33,.106),(39.83,.116),(40.045,.108),(40.165,.195),
                 (45.9,.195),(47.6,.155),(52,.155)])
release=np.clip((t-50.85)/(t[-1]-50.85),0,1)
opening=np.minimum(t/.15,1)
gain*=opening*(.5+.5*np.cos(np.pi*release))
wave('RubyBeyondDoor',dry*gain[:,None])
write_doorway_ambience(S)
