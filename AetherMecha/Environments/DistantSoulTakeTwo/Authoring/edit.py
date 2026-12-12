"""Cut the two forward walks through the dark relay and the reflecting pool."""
from pathlib import Path
from dataclasses import dataclass
import json,sys,numpy as np,cv2
base=Path(__file__).resolve().parents[1];src=base/'Source'
sys.path.insert(0,str(base.parent/'DistantSoulPhosphor/Authoring'))
import phosphor as prior
from phosphor import exposure,ease,green,relay_color
from master import packets,run
from songbook import optional_captions
media=prior.root/'TakeTwo';limit=222*24
approved=prior.root/'Distant_Soul_Phosphor_Revised.mp4'
film=prior.root/'Distant_Soul_The_Walk.mp4'
@dataclass(frozen=True)
class Shot:
    begin:int
    world:str
    take:int
    punch:float
    first:int=0
    last:int=168
    in_wall:bool=False
    extended:bool=False
    enter:int=6
    @property
    def end(self):return self.begin+self.last-self.first
def early(sec,world,take,punch,extend,enter):
    return Shot(round(sec*24),world,take,punch,last=228 if extend else 168,extended=extend,enter=enter)
cuts=[early(5.65,'Tunnel',0,1.06,True,44),early(35.85,'Forest',0,1.38,True,46),
      early(49.15,'Tunnel',1,1.16,False,26),early(60.04,'Forest',1,1.90,False,23)]
cuts.extend(Shot(c.begin,c.world,c.take,c.punch,c.first,c.last,c.in_wall) for c in prior.cuts[4:])
def ease5(t):
    t=np.clip(t,0,1);return t*t*t*(10+t*(-15+6*t))
def performance(world,i):return prior.image(media/(world+'Reveal')/f'{i:06}.jpeg')
def full(world,i,station):
    im=performance(world,i)
    return relay_color(im,i/24,station) if world=='Forest' else im
quads={}
def optical(shot,i,station):
    local=i-shot.begin+shot.first
    t=i/24.;world='Forest' if shot.world=='Tunnel' else 'Tunnel'
    p=local/(228. if shot.extended else 168.)
    feed=performance(world,i)
    if p==1.:return relay_color(feed,t,shot.take) if world=='Forest' else feed
    if shot.extended:
        beauty=prior.image(media/(shot.world+'Lead')/f'{local:06}.jpeg')
        matte=prior.image(media/(shot.world+'Key')/f'{local:06}.jpeg')
        if shot.world not in quads:quads[shot.world]=np.array(json.loads((src/(shot.world+'Lead.json')).read_text()),np.float32)
        quad=quads[shot.world][local];p=.72*p+.28*ease5(p)
    else:
        idx=shot.take*169+local
        beauty=prior.image(prior.media/(shot.world+'Beauty')/f'{idx:06}.jpeg')
        matte=prior.image(prior.media/(shot.world+'Matte')/f'{idx:06}.jpeg')
        quad=prior.quad_data[shot.world][shot.take,local]
    mask=ease((green(matte)-green(beauty)-10)/107)
    if shot.world=='Tunnel':out=prior.monitor(beauty,mask,quad,feed,shot,p,t)
    else:out=prior.water(beauty,mask,quad,feed,shot,p,t,station)
    age=i-shot.begin
    if age<shot.enter:
        incoming=ease5(age/(shot.enter-1)) if shot.enter>6 else ease((age+1)/7)
        out=exposure(full(shot.world,i,station),out,incoming)
    if shot.in_wall and shot.end-i<6:out=exposure(out,full('Tunnel',i,station),ease((i-shot.end+6)/6))
    return out
def picture(i):
    assert 0<=i<limit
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
