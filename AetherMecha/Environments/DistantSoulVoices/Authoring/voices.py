"""A full-width master with a two-person composition only on the scored harmonies."""
import json,sys,subprocess,os,time
from collections import deque
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import cv2
import numpy as np
from edit_score import state_at

source=Path(__file__).resolve().parents[1]/'Source'
env=source.parents[1]
approved=env/'DistantSoulCounterpoint/Source'
lyrics=env/'DistantSoulUndergrowth/Source'
sys.path.insert(0,str(lyrics.parent/'Authoring'))
from songbook import optional_captions
score=json.loads((source/'voice_edit.json').read_text())
root=Path('/mnt/MECHA/AetherMecha/Renders/DistantSoul')
rolls=root/'Voices/Plates'
previous=root/'Distant_Soul_Counterpoint.mp4'
movie=root/'Distant_Soul_Voices.mp4'
W,H=2560,1080
X=(np.arange(W,dtype=np.float32)+.5)/W

def smooth(a):
    a=np.clip(a,0.,1.)
    return a*a*(3.-2.*a)

def plate(role,i):
    path=rolls/('Tunnel' if role=='Jay' else 'Forest')/f'{i:06d}.jpeg'
    end=time.monotonic()+180
    while time.monotonic()<end:
        try:
            with path.open('rb') as f:
                f.seek(-2,2)
                if f.read(2)==b'\xff\xd9':break
        except (OSError,FileNotFoundError):pass
        time.sleep(.2)
    else:raise TimeoutError(path)
    im=cv2.imread(str(path))
    assert im is not None and im.shape==(H,W,3),path
    return im

def split(jay,forest):
    # Both frames keep the same optical scale, the same left/right order, and
    # the same six-pixel divider as the approved simultaneous performance.
    out=np.empty_like(jay)
    out[:,:W//2]=jay[:,W//4:3*W//4]
    out[:,W//2:]=forest[:,W//4:3*W//4]
    out[:,W//2-3:W//2+3]=(14,10,15)
    return out

def blend(a,b,columns):
    matte=np.tile(np.asarray(columns,dtype=np.float32)[None,:],(H,1))
    return cv2.blendLinear(a,b,1.-matte,matte)

def offset(img,dx):
    if dx==0:return img
    out=np.empty_like(img)
    if dx>0:
        out[:,:-dx]=img[:,dx:];out[:,-dx:]=img[:,-1:]
    else:
        n=-dx;out[:,n:]=img[:,:-n];out[:,:n]=img[:,:1]
    return out

def open_pane(main,guest,main_is_jay,p):
    # A soft exposure of the incoming singer precedes the moving frame edge.
    # In the reverse direction the same optical move resolves to a single shot.
    if p<=0:return main
    if p>=1:return split(main,guest) if main_is_jay else split(guest,main)
    u=X if main_is_jay else 1.-X
    sign=1 if main_is_jay else -1
    k=float(smooth((p-.14)/.86))
    main_dx=round(W*k*.25)
    lead=offset(main,sign*main_dx)
    arrival=offset(guest,-sign*round(W*.25))
    edge=1.-.5*k
    softness=.16*(1.-k)**.78+.00025
    frontier=smooth((u-edge+softness)/(2.*softness))*smooth(p/.48)
    # Fade only the outermost portion where the follow-pan runs out of negative.
    if main_dx:
        limit=1.-main_dx/W
        halo=min(.028,.22*k)
        guard=smooth((u-limit+halo)/max(.0001,halo))
        frontier=np.maximum(frontier,guard)
    breath=.29*np.sin(np.pi*min(1.,p/.82))**2
    glimpse=breath*np.exp(-.5*((u-.747)/.145)**2)
    alpha=frontier+(1.-frontier)*glimpse
    image=blend(lead,arrival,alpha)
    # Only the resolved two-camera composition has a hard divider.
    edge_alpha=float(smooth((p-.87)/.13))
    if edge_alpha:
        center=round(W*(edge if main_is_jay else 1.-edge))
        view=image[:,max(0,center-3):min(W,center+3)]
        view[:]=np.rint(view*(1.-edge_alpha)+np.array([14,10,15])*edge_alpha).astype(np.uint8)
    return image

def answer(old,new,to_forest,p):
    # A broad dissolve travels gently toward the side associated with the
    # incoming performer. Both cameras keep playing through every exposure.
    u=X if to_forest else 1.-X
    delay=(.5-u)*.38
    alpha=smooth(p+delay*4*p*(1.-p))
    return blend(old,new,alpha)

def picture(i):
    a,b,p=state_at(score,i)
    if a==b:
        img=split(plate('Jay',i),plate('Lhaeira',i)) if a=='Both' else plate(a,i)
    elif 'Both' in (a,b):
        solo=b if a=='Both' else a
        other='Lhaeira' if solo=='Jay' else 'Jay'
        img=open_pane(plate(solo,i),plate(other,i),solo=='Jay',1.-p if a=='Both' else p)
    else:img=answer(plate(a,i),plate(b,i),b=='Lhaeira',p)
    gain=min(1.,(i+1)/23.,(score['frames']-1-i)/17.)
    return img if gain==1. else cv2.convertScaleAbs(img,alpha=gain)

def encode():
    cv2.setNumThreads(1)
    tmp=rolls.parent/'.voices-encoding.mp4'
    chapters=approved/'chapters.ffmeta'
    args=['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','2560x1080','-r','24','-i','-','-i',str(previous),'-f','ffmetadata','-i',str(chapters),'-i',str(lyrics/'Distant_Soul.srt'),'-map','0:v:0','-map','1:a:0','-map','3:s:0','-map_chapters','2','-map_metadata','2','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-preset','fast','-crf','17','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','copy','-c:s','mov_text','-metadata:s:s:0','language=eng','-metadata:s:s:0','handler_name=Lyrics — Jay and Lhaeira','-disposition:s:0','0','-metadata','title=Distant Soul — Voices','-metadata','artist=jasonreek','-movflags','+faststart',str(tmp)]
    proc=subprocess.Popen(args,stdin=subprocess.PIPE,bufsize=1024*1024)
    try:
        with ThreadPoolExecutor(max_workers=4) as pool:
            frames=score['frames'];pending=deque(pool.submit(picture,i) for i in range(7))
            for i in range(frames):
                frame=pending.popleft().result()
                if i+7<frames:pending.append(pool.submit(picture,i+7))
                proc.stdin.write(memoryview(frame))
                if i and i%1200==0:print('Composited',i,'of',frames,flush=True)
        proc.stdin.close()
        if proc.wait():raise RuntimeError('Encoding failed')
    except BaseException:
        proc.kill();proc.wait();raise
    optional_captions(tmp);os.replace(tmp,movie);print(movie,flush=True)
if __name__=='__main__':encode()
