"""Author the maintenance enamel sign plate and the two edited stems for Spyder's pickup."""
from pathlib import Path
import json,subprocess,tempfile
import numpy as np
from scipy.io.wavfile import read,write
from scipy.signal import butter,sosfilt
from PIL import Image,ImageDraw,ImageFont,ImageFilter
D=Path(__file__).resolve().parents[1]/'Source'
def plate():
    rng=np.random.default_rng(472);w,h=1720,670
    y,x=np.mgrid[:h,:w];grain=rng.normal(0,2,(h,w))+.85*np.sin(x*.07+y*.05)
    img=Image.fromarray(np.uint8(np.clip(np.array([12,21,23])+grain[:,:,None],0,255)))
    d=ImageDraw.Draw(img);plex='/usr/share/fonts/truetype/ibm-plex/IBMPlexSansCondensed-'
    font=lambda size:ImageFont.truetype(plex+'SemiBold.ttf',size)
    mono=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf',27)
    d.rounded_rectangle((15,15,w-16,h-16),radius=19,outline=(95,94,76),width=5)
    d.rounded_rectangle((32,32,w-33,h-33),radius=10,outline=(60,69,66),width=2)
    d.text((86,48),'RC   /   CIVIL TRANSIT AUTHORITY',font=mono,fill=(152,155,132))
    d.text((1250,48),'UNDERWORKS   09',font=mono,fill=(153,151,124))
    d.line((81,107,w-83,107),fill=(101,103,86),width=2)
    d.text((78,113),'REFLUX CITY',font=font(167),fill=(225,192,114),stroke_width=1,stroke_fill=(228,190,102))
    d.text((83,310),'BORDER CHECK',font=font(153),fill=(242,179,65))
    d.line((85,535,w-80,535),fill=(104,100,75),width=2)
    d.text((87,569),'LOCK NINE    /    PUMP EXCHANGE',font=mono,fill=(163,169,139))
    d.text((1240,569),'ACCESS    09-B',font=mono,fill=(153,151,124))
    d.line((1192,148,1192,487),fill=(67,76,69),width=2)
    d.polygon([(1252,282),(1424,282),(1424,202),(1573,322),(1424,443),(1424,363),(1252,363)],fill=(248,177,60))
    for xx in (50,w-50):
        for yy in (51,h-51):
            d.ellipse((xx-8,yy-8,xx+8,yy+8),fill=(82,83,77),outline=(31,34,30),width=2);d.line((xx-4,yy+3,xx+4,yy-3),fill=(35,36,31),width=2)
    for _ in range(800):
        xx=rng.integers(5,w-6);yy=rng.integers(3,h-4);v=int(rng.integers(23,58))
        if xx<65 or xx>w-65 or yy<40 or yy>h-43 or rng.random()<.085:
            d.line((xx,yy,xx+rng.integers(2,16),yy+rng.integers(-1,2)),fill=(v+5,v,v-6),width=1)
    img.save(D/'T_BorderCheck_Enamel.png')
def sound():
    a=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(D/'Spyder_BorderCheck.mp3'),'-ac','1','-ar','48000','-f','f32le','-']),'<f4')
    sr=48000;a=sosfilt(butter(2,75,fs=sr,btype='highpass',output='sos'),a)
    a*=.104/max(.001,np.sqrt(np.mean(a*a)));a=.76*np.tanh(a/.76)
    d=np.pad(a[:,None]*np.array([[.97,1.]]),((0,12480),(0,0)))
    reflection=sosfilt(butter(2,[285,3800],fs=sr,btype='bandpass',output='sos'),a)
    for delay,left,right in [(.047,.105,.084),(.093,.052,.079),(.157,.035,.028),(.218,.019,.014)]:
        at=round(sr*delay);d[at:at+len(a)]+=reflection[:,None]*[left,right]
    write(D/'Spyder_BorderVoice.wav',sr,np.round(d*32767).astype('<i2'))
    air=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-stream_loop','-1','-ss','2','-i',str(D/'Abandoned_tunnel_amb_3.mp3'),'-t','7.5','-f','f32le','-ac','2','-ar','48000','-']),'<f4').reshape(-1,2)
    ts=np.arange(len(air))/sr;air=sosfilt(butter(2,1450,fs=sr,btype='lowpass',output='sos'),air,axis=0)
    air*=.022/max(.001,np.sqrt(np.mean(air*air)));air*=np.minimum(1,ts/.18)[:,None]
    # A low duct resonance rises in the arrow insert and dies into the opening cut.
    env=np.clip((ts-6.1)/.9,0,1)*np.clip((7.5-ts)/.18,0,1)
    air+=env[:,None]*(.021*np.sin(2*np.pi*53.4*ts)+.007*np.sin(2*np.pi*107*ts))[:,None]
    air*=np.clip((7.5-ts)/.14,0,1)[:,None]
    write(D/'Spyder_BorderAir.wav',sr,np.round(air*32767).astype('<i2'))
def mouth():
    audio=D/'Spyder_BorderCheck.mp3';out=D/'BorderCheck_Mouth.json'
    with tempfile.TemporaryDirectory() as work:
        wav=Path(work)/'speech.wav'
        subprocess.run(['ffmpeg','-v','error','-i',str(audio),'-ac','1','-ar','48000',str(wav)],check=True)
        subprocess.run(['/mnt/MECHA/Applications/Rhubarb-Lip-Sync-1.14.0-Linux/rhubarb','-q','-f','json','-o',str(out),str(wav)],check=True)
    cues=json.loads(out.read_text());cues['metadata']['soundFile']=audio.name;out.write_text(json.dumps(cues,indent=2)+'\n')
if __name__=='__main__':plate();sound();mouth()
