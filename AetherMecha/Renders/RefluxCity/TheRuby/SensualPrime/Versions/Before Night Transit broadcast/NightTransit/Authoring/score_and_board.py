from pathlib import Path
import subprocess
import numpy as np
from scipy.io.wavfile import write
from PIL import Image,ImageDraw,ImageFont
out=Path(__file__).resolve().parents[1]/'Source'
ink=(117,222,222); red=(245,111,57)
im=Image.new('RGB',(1200,570),(4,12,17));d=ImageDraw.Draw(im)
def typeface(size,mono=False):
    return ImageFont.truetype('/usr/share/fonts/truetype/ibm-plex/'+('IBMPlexMono-Medium.ttf' if mono else 'IBMPlexSansCondensed-Bold.ttf'),size)
def label(x,y,txt,sz,color,mono=False):
    d.text((x,y),txt,font=typeface(sz,mono),fill=color)
label(40,22,'REFLUX CITY  /  LOWER TRANSIT',40,ink,True)
d.line((42,100,1155,100),fill=ink,width=4)
label(36,99,'LOCK NINE',152,(180,212,214))
label(46,282,'SIGNAL LOST',95,red)
d.line((45,440,1145,440),fill=(42,90,97),width=3)
points=[(56,504),(243,504),(310,472),(525,472),(592,505),(726,505),(790,475),(1137,475)]
d.line(points,width=7,fill=(70,144,150))
for i,(x,y) in enumerate(points):
    d.ellipse((x-8,y-8,x+8,y+8),fill=red if i==4 else ink)
for y in range(0,570,4):
    d.line((0,y,1200,y),fill=(11,20,22),width=1)
im.transpose(Image.Transpose.FLIP_LEFT_RIGHT).save(out/'T_LockNineSignal.png')
# Use the opening of the cue. Preserve the stereo image and the score's natural dynamics.
audio=np.frombuffer(subprocess.check_output(['ffmpeg','-nostdin','-v','error','-i','/home/jasonr/Downloads/X-999.mp3','-map','0:a:0','-t','30','-ar','48000','-ac','2','-f','f32le','-']),'<f4').reshape(-1,2)
env=np.ones(len(audio));env[-62400:]=np.cos(np.linspace(0,np.pi/2,62400))**2
write(out/'X999_NightTransit.wav',48000,np.clip(np.rint(audio*env[:,None]*.84*32767),-32768,32767).astype('<i2'))

