"""Edit the two moving performances around the original wall glass and Stillwater pond."""
from dataclasses import dataclass
from pathlib import Path
import json,math,sys,time
import cv2
import numpy as np

folder=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(folder.parent/'DistantSoulReflections/Authoring'))
import reflections as glass
from reflections import ease,exposure,green,relay_color
from voices import split,open_pane
root=glass.root
media=root/'Phosphor'
source=root/'Distant_Soul_Reflections.mp4'
film=root/'Distant_Soul_Phosphor_Revised.mp4'
W,H=glass.W,glass.H
limit=5506
reveal=222*24
plate_length=169
quad_data={loc:np.array(json.loads((folder/'Source'/(loc+'.json')).read_text()),np.float32) for loc in ('Tunnel','Forest')}
screen_uv=np.dstack(np.meshgrid(np.linspace(0,W-1,440,dtype=np.float32),np.linspace(0,H-1,186,dtype=np.float32)))
@dataclass(frozen=True)
class Passage:
    begin:int
    world:str
    take:int
    punch:float
    first:int=0
    last:int=168
    in_wall:bool=False
    @property
    def end(self):return self.begin+self.last-self.first
def at(t,world,take,punch,first=0,last=168,in_wall=False):
    return Passage(round(t*24),world,take,punch,first,last,in_wall)
# The first harmony comes through the wall, with both singers audible. The first
# divided frame is reserved for the full-colour reveal on frame 5328.
cuts=[at(8.50,'Tunnel',0,1.08),at(25.38,'Forest',0,2.60),
      at(47.75,'Tunnel',1,1.23),at(60.04,'Forest',1,2.80),
      at(79.66,'Tunnel',0,1.14,7,119,True),at(96.45,'Tunnel',1,1.06),
      at(154.92,'Forest',2,2.52),at(172.42,'Tunnel',2,1.16),
      at(195.17,'Forest',0,2.54,22),at(204.85,'Tunnel',2,1.28)]
def image(path):
    # MRQ can still be writing the last scanline while the next shot is queued.
    stop=time.monotonic()+300
    while time.monotonic()<stop:
        try:
            with path.open('rb') as f:
                f.seek(-2,2);ready=f.read()==b'\xff\xd9'
            if ready:
                im=cv2.imread(str(path))
                if im is not None and im.shape==(H,W,3):return im
        except (FileNotFoundError,OSError):pass
        time.sleep(.45)
    raise RuntimeError(f'Missing or incomplete camera frame {path}')
def performance(world,i):
    return image(media/(world+'Reveal')/f'{i:06d}.jpeg')
def full(world,i,station):
    im=performance(world,i)
    return relay_color(im,i/24.,station) if world=='Forest' else im

def water(beauty,mask,quad,jay,shot,p,t,station):
    # Fit the virtual image behind the surface while its position stays anchored
    # to the actual water. The surrounding woods stay on the receiver.
    backing=relay_color(beauty,t,station)
    fx=1.-ease((p-.57)/.42)
    grid=glass.stretch(quad,1.+.55*fx,1.+1.5*fx)
    center=grid.mean(axis=0);axis=((grid[1]+grid[2])-(grid[0]+grid[3]))*.5
    width=float(np.linalg.norm(axis));tilt=math.atan2(axis[1],axis[0])*.16
    right=np.float32([math.cos(tilt),math.sin(tilt)])*width/2
    down=np.float32([-math.sin(tilt),math.cos(tilt)])*width*H/W/2*(1.-.17*fx)
    projected=np.float32([center-right-down,center+right-down,center+right+down,center-right+down])
    align=float(ease((p-.63)/.30));projected=(1-align)*projected+align*glass.corners
    paint=glass.mapped_feed(jay,shot,p,t)
    if p<.76:
        paint=exposure(relay_color(paint,t,station),paint,.12+.88*ease((p-.22)/.54))
    hom=cv2.getPerspectiveTransform(glass.corners,projected)
    incoming=cv2.warpPerspective(paint,hom,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    uv=cv2.perspectiveTransform(screen_uv,np.linalg.inv(hom))
    u=uv[:,:,0]*2/(W-1)-1;v=uv[:,:,1]*2/(H-1)-1
    radius=np.sqrt(u*u+v*v);w=float(ease((p-.64)/.33))
    noise=(.035*np.sin(v*16+t*2.2)+.025*np.sin(u*12-v*5-t*2.5))*(1-w)
    visibility=ease((1.07+1.15*w+noise-radius)/.46)
    visibility*=1.-(.045+.045*np.sin(v*23+u*4+t*2.3))*(1-w)
    alpha=cv2.resize(visibility,(W,H))*mask
    highlights=cv2.cvtColor(beauty,cv2.COLOR_BGR2GRAY).astype(np.float32)/255
    alpha*=1.-.28*fx*highlights**.65
    frame=exposure(backing,incoming,alpha*(.71+.29*ease((p-.05)/.65)))
    ripple=np.maximum(0,np.cos(39*radius-t*4.8+.58*np.sin(v*5)))**8
    ripple*=np.exp(-((radius-1.02)/.27)**2)*(1-w)*.09
    rim=cv2.resize(ripple,(W,H))*mask
    luminous=np.empty_like(frame);luminous[:]=(150,151,115)
    frame=exposure(frame,luminous,rim)
    return exposure(frame,jay,ease((p-.86)/.14)) if p>.86 else frame

def monitor(beauty,mask,quad,forest,shot,p,t):
    feed=glass.mapped_feed(forest,shot,p,t)
    hom=cv2.getPerspectiveTransform(glass.corners,quad)
    # Let the masonry fall away while preserving a little reflected mint on
    # the bezel. Measure spill on the wall plane so it tracks the fixture.
    uv=cv2.perspectiveTransform(screen_uv,np.linalg.inv(hom))
    dx=np.maximum(np.abs(2*uv[:,:,0]/(W-1)-1)-1.,0.)
    dy=np.maximum(np.abs(2*uv[:,:,1]/(H-1)-1)-1.25,0.)*H/W
    halo=np.exp(-6.0*np.hypot(dx,dy)).astype(np.float32)
    phase=shot.take*1.73
    ripple=1.+.032*np.sin(t*5.1+phase)-.075*max(0.,np.sin(t*2.6+phase))**18
    rim=cv2.resize(halo,(W,H))*ripple
    ambient=cv2.transform(beauty,np.float32([[.43,.49,.08],[.16,.71,.13],[.12,.47,.41]]))
    outside=np.clip(ambient*(.125+.16*rim[:,:,None])+rim[:,:,None]*np.float32([3.2,4.4,1.6]),0,255).astype(np.uint8)
    warped=cv2.warpPerspective(feed,hom,(W,H))
    active=cv2.warpPerspective(np.full((H,W),255,np.uint8),hom,(W,H)).astype(np.float32)/255
    black=cv2.add(cv2.multiply(outside,(.10,.10,.10,0)),(7,6,3,0))
    frame=exposure(exposure(outside,black,mask),warped,active*mask*(.76+.24*ease((p-.11)/.60)))
    return exposure(frame,feed,ease((p-.92)/.08)) if p>.92 else frame

def optical(shot,i,station):
    local=i-shot.begin+shot.first;t=i/24.;p=local/(plate_length-1)
    receiving='Forest' if shot.world=='Tunnel' else 'Tunnel'
    feed=performance(receiving,i)
    if local==168:return relay_color(feed,t,shot.take) if receiving=='Forest' else feed
    idx=shot.take*plate_length+local
    base=image(media/(shot.world+'Beauty')/f'{idx:06d}.jpeg')
    matte=image(media/(shot.world+'Matte')/f'{idx:06d}.jpeg')
    mask=ease((green(matte)-green(base)-10)/107)
    quad=quad_data[shot.world][shot.take,local]
    frame=monitor(base,mask,quad,feed,shot,p,t) if shot.world=='Tunnel' else water(base,mask,quad,feed,shot,p,t,station)
    elapsed=i-shot.begin
    if elapsed<6:frame=exposure(full(shot.world,i,station),frame,ease((elapsed+1)/7.))
    if shot.in_wall and shot.end-i<6:
        frame=exposure(frame,full('Tunnel',i,station),ease((i-shot.end+6)/6.))
    return frame

def picture(i):
    if i>=reveal:
        jay=performance('Tunnel',i);forest=performance('Forest',i)
        if i>5504:return open_pane(forest,jay,False,1.-(i-5504)/13.)
        return split(jay,forest)
    world='Tunnel';station=0
    for shot in cuts:
        if i<shot.begin:break
        if i<=shot.end:return optical(shot,i,station)
        if shot.world=='Tunnel':
            station=shot.take
            if not shot.in_wall:world='Forest'
        else:world='Tunnel'
    frame=full(world,i,station)
    return cv2.convertScaleAbs(frame,alpha=(i+1)/23) if i<22 else frame
