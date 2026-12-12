"""Two practical surfaces carry the time-locked performances between the sets."""
from pathlib import Path
from dataclasses import dataclass
import json,math,sys
import cv2
import numpy as np
folder=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(folder.parent/'DistantSoulVoices/Authoring'))
import voices
root=voices.root
passes=root/'Reflections'
approved=root/'Distant_Soul_Voices.mp4'
movie=root/'Distant_Soul_Reflections.mp4'
W,H=2560,1080
guide={k:np.array(json.loads((folder/'Source'/(k+'.json')).read_text()),np.float32) for k in ('Forest','Tunnel')}
xx,yy=np.meshgrid(np.linspace(-1,1,360,dtype=np.float32),np.linspace(-1,1,152,dtype=np.float32))
corners=np.float32([(0,0),(W-1,0),(W-1,H-1),(0,H-1)])
def ease(v):
    v=np.clip(v,0,1)
    return v*v*(3-2*v)
@dataclass
class Cue:
    start:int
    local:int
    take:int
    world:str
    punch:float
    def end(self):return self.start+120-self.local
    @property
    def receiver(self):return 'Jay' if self.world=='Forest' else 'Lhaeira'
    @property
    def sender(self):return 'Lhaeira' if self.world=='Forest' else 'Jay'
def cue(t,start,take,setname,scale):return Cue(round(t*24),start,take,setname,scale)
entries=[
    cue(8.92,0,0,'Tunnel',1.05),
    cue(26.25,0,0,'Forest',2.60),
    cue(48.25,0,1,'Tunnel',1.23),
    cue(62.04,0,1,'Forest',2.95),
    cue(156.92,0,2,'Forest',2.65),
    cue(174.95,4,2,'Tunnel',1.22),
    cue(198.00,46,0,'Forest',2.70),
    cue(207.91,35,1,'Tunnel',1.37)]
# Render the last protected GOP directly from the approved negative. This also
# retains the original match dissolve from woodland ironwork into subway roots.
splice_frame=5162
def original(i):return voices.picture(i)
def source_frame(i):
    for shot in entries:
        if shot.start<=i<=shot.end():return transition(shot,i)
        if shot.world=='Tunnel' and shot.end()<i<=shot.end()+16:
            direct=voices.plate(shot.receiver,i)
            phosphor=relay_color(direct,i/24,shot.take)
            return exposure(phosphor,direct,ease((i-shot.end())/16))
    if i<67.17*24:
        role='Jay'
        for shot in entries[:4]:
            if i>shot.end():role=shot.receiver
        image=voices.plate(role,i)
        return cv2.convertScaleAbs(image,alpha=(i+1)/23.) if i<22 else image
    if 142*24<=i<162.4*24:
        return voices.plate('Lhaeira' if i<entries[4].start else 'Jay',i)
    return original(i)
def exposure(image,feed,alpha):
    if np.isscalar(alpha):return cv2.addWeighted(image,1-float(alpha),feed,float(alpha),0)
    alpha=np.clip(alpha,0,1).astype(np.float32)
    return cv2.blendLinear(image,feed,1-alpha,alpha)
def green(im):
    b,g,r=cv2.split(im.astype(np.float32))
    return g-np.maximum(b,r)
def read_pass(shot,layer,j):
    p=passes/(shot.world+layer)/f'{shot.take*121+j:06d}.jpeg'
    image=cv2.imread(str(p))
    if image is None:raise FileNotFoundError(p)
    return image
def stretch(quad,sx,sy):
    m=cv2.getPerspectiveTransform(corners,quad)
    v=corners.copy()
    v[:,0]=(v[:,0]-(W-1)/2)*sx+(W-1)/2
    v[:,1]=(v[:,1]-(H-1)/2)*sy+(H-1)/2
    return cv2.perspectiveTransform(v[None],m)[0]
# In the original GhostGlass material the tube modulates in glass UV space.
# The active 2.37:1 picture occupies 80.3% of the industrial CRT's height.
uv_y=(.50+(np.arange(H,dtype=np.float32)[:,None]/(H-1)-.50)*(198*H/W)/104)
uv_x=np.linspace(0,1,W,dtype=np.float32)[None,:]
tube_scan=.72+.28*np.sin(uv_y*605.)
tube_vignette=np.clip(1.1-((uv_x-.5)*1.6)**2-((uv_y-.5)*1.6)**2,0,1)
levels=np.arange(256,dtype=np.float32)/255
to_linear=np.where(levels<=.04045,levels/12.92,((levels+.055)/1.055)**2.4)
transfer=np.linspace(0,1,4096,dtype=np.float32)
to_display=np.rint(255*np.where(transfer<=.0031308,12.92*transfer,1.055*transfer**(1/2.4)-.055)).clip(0,255).astype(np.uint8)
def relay_color(frame,t,take):
    linear=cv2.LUT(frame,to_linear)
    blue,green,red=cv2.split(linear)
    luminance=np.maximum(.00001,.2126*red+.7152*green+.0722*blue)**.88
    station=(2860,4940,6500)[take]
    breathe=(.5+.5*np.sin(t*.78+station*.002))**2
    roll=.023*np.exp(-np.abs((t*.21)%1.-uv_y)*58.)
    gain=(.99+1.78*breathe)*tube_vignette*tube_scan
    # Match the practical's dim mint, blue-black glass and surviving eye colour.
    # Display exposure compensates the camera move while keeping the modulation.
    exposure=.105/(1.+.68*breathe)
    out=[]
    for f,phosphor,black in [(blue,.69,.010),(green,.75,.008),(red,.24,.002)]:
        signal=(phosphor*5.3*luminance+.92*f)*gain+black+roll
        signal=signal*exposure
        signal=signal/(1.+signal*.54)
        out.append(to_display[(signal*4095).clip(0,4095).astype(np.uint16)])
    return cv2.merge(out)
def mapped_feed(feed,shot,p,t):
    # The face first resolves through a different optical medium. Refraction,
    # the optical punch-in, and the phosphor pattern subside as the lens crosses.
    water=shot.world=='Forest'
    effect=float(1-ease((p-.48)/.50))
    lens=float(1-ease((p-.55)/.45)) if water else effect
    k=(shot.punch-1)*lens+1.
    u=xx/k;v=yy/k-(.52 if water else .145)*(1.-1./k)
    if water:
        wave=(np.sin(yy*32+xx*3.5+t*2.5)+.48*np.sin(yy*53-xx*4.2-t*3.3))
        u=u+.0062*effect*wave
        v=v+.0044*effect*np.cos(yy*25+xx*7-t*2.)
    maps=[cv2.resize((g+1)*s/2,(W,H),interpolation=cv2.INTER_LINEAR) for g,s in ((u,W-1),(v,H-1))]
    pic=cv2.remap(feed,*maps,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    if water:
        cast=cv2.transform(pic,np.float32([[1.03,.13,.04],[.06,.84,.055],[.09,.07,.87]]))
        pic=exposure(pic,cast,.77*effect)
        return pic
    return relay_color(pic,t,shot.take)
def transition(shot,i):
    j=i-shot.start+shot.local
    p=j/120.;water=shot.world=='Forest'
    b=read_pass(shot,'Beauty',j);m=read_pass(shot,'Matte',j)
    recv=voices.plate(shot.receiver,i)
    if j==120:return recv if water else relay_color(recv,i/24,shot.take)
    # The emitting surface and the clean exposure were photographed with the
    # same lens. The difference leaves hands, hair, reeds and the bezel in front.
    surface=ease((green(m)-green(b)-10)/107)
    quad=guide[shot.world][shot.take,j]
    t=i/24
    fx=1.-ease((p-.57)/.42)
    if water:
        # A reflected person stands behind the water plane in virtual space.
        # Anchor his gaze on the measured surface but keep the face upright
        # as the camera crosses the bank. Only the ripples follow its grazing angle.
        grid=stretch(quad,1.+.55*fx,1.+1.5*fx)
        center=grid.mean(axis=0)
        axis=((grid[1]+grid[2])-(grid[0]+grid[3]))/2
        width=float(np.linalg.norm(axis))
        tilt=math.atan2(axis[1],axis[0])*.16
        right=np.float32([math.cos(tilt),math.sin(tilt)])*width/2
        down=np.float32([-math.sin(tilt),math.cos(tilt)])*width*H/W/2*(1.-.17*fx)
        quad=np.float32([center-right-down,center+right-down,center+right+down,center-right+down])
        align=float(ease((p-.63)/.30))
        quad=(1-align)*quad+align*corners
    paint=mapped_feed(recv,shot,p,t)
    hom=cv2.getPerspectiveTransform(corners,quad)
    project=lambda im:cv2.warpPerspective(im,hom,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
    incoming=project(paint)
    if water:
        incoming=cv2.warpPerspective(paint,hom,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        # Sample the continuous reflected field beyond the photographed aperture.
        # There is no rectangular border in water, including during the plunge.
        gx,gy=np.meshgrid(np.linspace(0,W-1,440,dtype=np.float32),np.linspace(0,H-1,186,dtype=np.float32))
        screen=np.dstack((gx,gy))
        uv=cv2.perspectiveTransform(screen,np.linalg.inv(hom))
        u=uv[:,:,0]*2/(W-1)-1;v=uv[:,:,1]*2/(H-1)-1
        radius=np.sqrt(u*u+v*v)
        w=float(ease((p-.64)/.33))
        shiver=(.035*np.sin(v*16+t*2.2)+.025*np.sin(u*12-v*5-t*2.5))*(1-w)
        local=ease((1.07+1.15*w+shiver-radius)/.46)
        local*=1.-(.045+.045*np.sin(v*23+u*4+t*2.3))*(1-w)
        alpha=cv2.resize(local,(W,H),interpolation=cv2.INTER_LINEAR)*surface
        highlights=cv2.cvtColor(b,cv2.COLOR_BGR2GRAY).astype(np.float32)/255
        alpha*=1.-.28*fx*highlights**.65
        emergence=.71+.29*ease((p-.05)/.65)
        result=exposure(b,incoming,alpha*emergence)
        ripple=np.maximum(0,np.cos(39*radius-t*4.8+.58*np.sin(v*5)))**8
        ripple*=np.exp(-((radius-1.02)/.27)**2)*(1-w)*.09
        rim=cv2.resize(ripple,(W,H))*surface
        luminous=np.empty_like(result);luminous[:]=(161,128,180)
        result=exposure(result,luminous,rim)
    else:
        # Erase the photographed standby image across all the glass, including
        # the letterbox and its edge, before adding the live image to the glass.
        dark=cv2.transform(b,np.float32([[.105,.016,.009],[.012,.099,.008],[.014,.008,.096]]))
        dark=cv2.add(dark,(11,7,9,0))
        base=exposure(b,dark,surface)
        aperture=project(np.ones((H,W),np.uint8)*255).astype(np.float32)/255
        result=exposure(base,incoming,aperture*surface*(.76+.24*ease((p-.11)/.60)))
    # A partial reflection on curved water becomes the direct performance. As
    # perspective converges the last lens exposure is the exact receiving frame.
    clean=float(ease((p-(.86 if water else .92))/(.14 if water else .08)))
    if clean:result=exposure(result,recv if water else paint,clean)
    enter=i-shot.start
    if enter<5:
        result=exposure(voices.plate(shot.sender,i),result,ease((enter+1)/6))
    return result
