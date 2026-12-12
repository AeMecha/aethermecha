"""Check both deliveries for timing, frame count, stereo alignment, and readable launch."""
from pathlib import Path
import subprocess, json, numpy as np
from scipy.io import wavfile
here=Path(__file__).resolve().parents[1]
render=Path('/mnt/MECHA/AetherMecha/Renders/BeachNight')
sr,mix=wavfile.read(here/'Source/BeachNight_Master.wav')
mix=mix.astype(np.float64)/32768
for height in [1080,2160]:
    name=render/f'Beach_Night_Shoreline_Reveal_{height}p.mp4'
    p=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(name)]))
    v,a=p['streams']
    assert (v['height'],v['width'],v['r_frame_rate'],int(v['nb_frames']))==(height,height*16//9,'24/1',2112)
    assert a['channels']==2 and int(a['sample_rate'])==sr and abs(float(p['format']['duration'])-88)<.001
    raw=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-i',str(name),'-map','0:a:0','-f','f32le','pipe:1'])
    sound=np.frombuffer(raw,dtype='<f4').reshape(-1,2)[:len(mix)]
    assert len(sound)==len(mix)
    for start,end in [(5,15),(43,49),(50,59),(64,81),(83,87)]:
        l=slice(start*sr,end*sr,9)
        agreement=min(np.corrcoef(mix[l,i],sound[l,i])[0,1] for i in (0,1))
        assert agreement>.975,(name,start,agreement)
    print(name.name, v['nb_frames'],'frames',height,'pixels high, 88 seconds, stereo audio aligned')

from scipy import ndimage
def picture(frame,name='Beach_Night_Shoreline_Reveal_1080p.mp4'):
    cmd=['ffmpeg','-nostdin','-v','error','-ss',f'{frame/24:.8f}','-i',str(render/name),'-frames:v','1','-vf','scale=1280:720','-f','rawvideo','-pix_fmt','rgb24','pipe:1']
    return np.frombuffer(subprocess.check_output(cmd),np.uint8).reshape(720,1280,3)
def measure_orb(image):
    red,green,blue=image.astype(float).transpose(2,0,1)
    mask=(red>138)&(green>44)&(red>1.12*green)&(green>1.46*blue)
    mask[480:]=False
    labels,n=ndimage.label(mask)
    if not n:return 0,None
    n=int(np.bincount(labels.ravel())[1:].argmax())+1
    y,x=np.where(labels==n)
    return len(x),(round(x.mean()),round(y.mean()))
frames=(216,816,920,1055,1128,1176,1200,1248,1296,1440,1680,1920,2004,2058,2110)
images={f:picture(f) for f in frames}
sizes={f:measure_orb(images[f]) for f in (816,920,1055,1128,1176,1200,1248,1296)}
print('Orange core area and position at 720p',sizes)
assert min(sizes[f][0] for f in (816,920,1055))>50
assert sizes[1055][0]>sizes[1128][0]>sizes[1200][0] and sizes[1248][0]<sizes[1200][0] and sizes[1296][0]<7
disks=[]
for frame in (816,920,1055):
    img=images[frame].astype(float);area,(cx,cy)=sizes[frame];radius=(area/np.pi)**.5
    y,x=np.ogrid[:720,:1280];dist=np.hypot(x-cx,y-cy)
    halo=img[:,:,0][(dist>radius*1.15)&(dist<radius*1.8)].mean()
    sky=img[:,:,0][(dist>radius*4.)&(dist<radius*6.)].mean()
    core=img[cy-4:cy+5,cx-4:cx+5,1]
    print('Hover',frame,'halo lift',round(halo-sky,1),'surface variation',round(core.std(),1))
    assert halo>sky+4 and core.std()>2
    disks.append(core)
assert np.abs(disks[0]-disks[1]).mean()>2
last=images[2110]

print('Final black',last.max())
assert last.max()<8
for frame in (1296,1440,1680,1920,2004):
    rgb=images[frame].mean(2)
    assert np.median(rgb)<24 and (rgb>40).sum()>70,(frame,np.median(rgb),(rgb>40).sum())
    print('Starfield frame',frame,'median',np.median(rgb),'bright pixels',(rgb>40).sum())
assert sum(abs(images[1920].astype(float)-images[1440]).mean(2).ravel()>15)>150
assert np.abs(mix[-2400:]).mean()<np.abs(mix[78*sr:80*sr]).mean()*.08
# Check the encoded lens push across independent one-second spans, including late in the flight.
import cv2
for second in (59,68,79):
    image0=cv2.cvtColor(picture(second*24),cv2.COLOR_RGB2GRAY)
    image1=cv2.cvtColor(picture((second+1)*24),cv2.COLOR_RGB2GRAY)
    centers=cv2.goodFeaturesToTrack(image0,600,.012,9)
    ends,valid,err=cv2.calcOpticalFlowPyrLK(image0,image1,centers,None,winSize=(25,25),maxLevel=3)
    reverse,back,_=cv2.calcOpticalFlowPyrLK(image1,image0,ends,None,winSize=(25,25),maxLevel=3)
    starts=centers[:,0,:];move=ends[:,0,:]-starts
    r=starts-np.array([640.,360.]);length=np.linalg.norm(r,axis=1)
    keep=(valid[:,0]==1)&(back[:,0]==1)&(np.linalg.norm(reverse[:,0,:]-starts,axis=1)<1.1)&(length>110)&(length<550)
    radial=(move*r).sum(axis=1)/np.maximum(length,1)
    print('Outward star motion',second,'s:',keep.sum(),'tracks, median px/s',round(np.median(radial[keep]),2))
    assert keep.sum()>35 and np.median(radial[keep])>.7
# Once the surf has receded the space passage should contain the same continuous recording.
song='/home/jasonr/Music/AetherMecha/strangeWorld.mp3'
source=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',song,'-ar',str(sr),'-ac','2','-t','40','-f','f32le','pipe:1']),'<f4').reshape(-1,2)
for t in (61,75):
    origin=source[(t-44)*sr:(t-41)*sr:7,0]
    completed=sound[t*sr:(t+3)*sr:7,0]
    assert np.corrcoef(origin,completed)[0,1]>.98
# Compare isolated bright star footprints at the same lens positions in both cuts.
def star_footprint(second,movie):
    a=picture(second*24,movie).mean(2)
    _,_,stats,_=cv2.connectedComponentsWithStats((a>47).astype('uint8'))
    return np.percentile(stats[1:,cv2.CC_STAT_AREA],99),len(stats)-1
for t in (55,66,79):
    previous,_=star_footprint(t,'Beach_Night_Open_Space_1080p.mp4')
    current,count=star_footprint(t,'Beach_Night_Shoreline_Reveal_1080p.mp4')
    print('Bright-star area at',t,'s:',round(previous,1),'to',round(current,1),'pixels;',count,'stars')
    assert count>180 and current<previous*.64
