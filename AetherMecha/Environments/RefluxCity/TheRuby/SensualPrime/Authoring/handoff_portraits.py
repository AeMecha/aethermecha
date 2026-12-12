"""Bake the supplied near-side portrait detail into the actors' existing animated face UVs."""
from pathlib import Path
import json,sys
import cv2,numpy as np
from scipy.interpolate import LinearNDInterpolator
from PIL import Image
root=Path('/mnt/MECHA/AetherMecha/Characters')
out=Path(__file__).resolve().parents[1]/'Source/HandoffCast'
source=Path(sys.argv[1])
def ease(a,b,x):
    h=np.clip((x-a)/(b-a),0,1);return h*h*(3-2*h)
def bake(n,slot,file):
    data=json.loads((source/(n+('_body.json' if slot=='Skin' else '_face.json'))).read_text());v=np.array(data['v'],dtype=np.float32)
    image=np.asarray(Image.open(root/n/'Textures'/file).convert('RGB').resize((1536,1536))).copy()
    h,w=image.shape[:2];pos=np.zeros((h,w,3),np.float32);valid=np.zeros((h,w),np.uint8)
    for tri,uv,m in data['tri']:
        if m!=n+'_'+slot:continue
        xy=np.array(uv)*[w,-h]+[-.5,h-.5];lo=np.maximum(np.floor(xy.min(0)).astype(int),0);hi=np.minimum(np.ceil(xy.max(0)).astype(int)+1,[w,h])
        if np.any(lo>=hi):continue
        try:inv=np.linalg.inv((xy[1:]-xy[0]).T)
        except np.linalg.LinAlgError:continue
        xx,zz=np.meshgrid(np.arange(lo[0],hi[0]),np.arange(lo[1],hi[1]));bar=(np.stack((xx,zz),-1)-xy[0])@inv.T
        sel=(bar.min(-1)>=-.003)&(bar.sum(-1)<=1.003); pts=v[tri]
        pos[zz[sel],xx[sel]]=pts[0]+bar[sel]@(pts[1:]-pts[0]);valid[zz[sel],xx[sel]]=1
    z=pos[:,:,2];x=np.abs(pos[:,:,0]);y=pos[:,:,1]
    pic=Image.open(Path('/home/jasonr/Pictures/AetherMecha')/(('AL' if n=='Al' else n)+'_avatar.png')).convert('RGB').resize((550,550),Image.Resampling.LANCZOS)
    photo=np.asarray(pic).copy()
    # Remove the spectacle wire from the sample. Al's glasses are separate fitted geometry.
    if n=='Al':
        mask=np.zeros(photo.shape[:2],np.uint8)
        cv2.polylines(mask,[np.array([(171,151),(271,135),(290,131),(325,133),(362,146),(387,160),(378,180),(366,191),(346,194),(294,178),(277,166),(276,141)],np.int32)],False,255,9)
        photo=cv2.inpaint(photo,mask,5,cv2.INPAINT_TELEA)
    # Registration of cheek, orbital shelf, nose, philtrum, mouth corner and jaw.
    landmarks=[(0,1.745),(.05,1.72),(.086,1.68),(.092,1.643),(.089,1.609),(.088,1.58),(.086,1.55),(.073,1.525),(.040,1.512),(0,1.50),
               (0,1.688),(0,1.65),(0,1.623),(.025,1.629),(.050,1.635),(.070,1.631),
               (.016,1.609),(.046,1.606),(.070,1.609),(.052,1.593),(.033,1.594),(.065,1.575),(.041,1.572),
               (0,1.59),(0,1.575),(.015,1.563),(.020,1.558),(0,1.558),(0,1.551),(.034,1.546),(0,1.544),(0,1.531),(.040,1.531)]
    coords=([(318,24),(240,42),(196,88),(181,122),(180,162),(194,210),(219,256),(244,292),(309,329),(361,337),
             (355,76),(372,105),(382,139),(353,138),(316,135),(280,141),(365,161),(322,160),(291,153),(314,178),(344,179),(276,209),(314,212),
             (385,176),(402,205),(385,214),(371,216),(390,222),(385,241),(326,251),(373,253),(365,277),(316,268)] if n=='Al' else
            [(270,13),(196,24),(147,60),(126,100),(127,147),(132,205),(147,251),(178,307),(241,341),(309,354),
             (322,88),(324,115),(322,145),(290,135),(251,127),(213,133),(309,167),(263,164),(227,161),(254,181),(287,183),(208,212),(251,212),
             (328,187),(348,216),(320,226),(300,227),(333,235),(325,247),(244,255),(314,262),(304,286),(249,278)])
    mapping=LinearNDInterpolator(landmarks,coords,fill_value=-1)
    idx=np.where((valid>0)&(y<-.009)&(x<.095)&(z>1.49));xx=x[idx];zz=z[idx]
    pc=mapping(xx,zz).astype('float32')
    field=np.full((*x.shape,2),-1,np.float32);field[idx]=pc
    detail=photo.astype(float);lum=cv2.cvtColor(photo,cv2.COLOR_RGB2GRAY).astype(float)
    fine=(lum-cv2.GaussianBlur(lum,(0,0),9)).astype('float32')
    mid=(cv2.GaussianBlur(lum,(0,0),5)-cv2.GaussianBlur(lum,(0,0),32)).astype('float32')
    lookup=lambda i:cv2.remap(i,field[:,:,0],field[:,:,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    detail=8*np.tanh(lookup(fine)/15)+3*np.tanh(lookup(mid)/19)
    # The rig supplies the eyelids, lips and eyebrows. Keep the sampled detail on skin.
    orbit=np.exp(-((x-.045)/.030)**4-((z-1.605)/.011)**4)
    lips=np.exp(-(x/.033)**4-((z-1.544)/.007)**4)
    brows=np.exp(-((x-.043)/.035)**4-((z-1.630)/.012)**4)
    dmask=(1-orbit)*(1-lips)*(1-brows)*(field[:,:,0]>=0)*ease(.002,.058,-y)
    dmask*=1-ease(.077,.093,x)
    noise=np.random.default_rng(716).normal(0,1.65,(h,w)).astype('float32')
    skin=np.array([174,122,97] if n=='Al' else [173,119,91],np.float32)
    shade=detail*dmask+noise
    # Local blush, temples and mouth corners keep the skin readable under the house lamps.
    blush=np.exp(-((x-.058)/.033)**2-((z-1.58)/.022)**2)
    color=skin+shade[:,:,None]+blush[:,:,None]*[5,-1.5,-2.5]
    raw=image.astype(float)
    oldlum=raw.mean(2);smooth=cv2.GaussianBlur(oldlum,(0,0),7)
    color+=np.clip(oldlum-smooth,-11,11)[:,:,None]*.16
    if n=='Chuck':
        cheek=1.552+.038*ease(.026,.091,x)
        beard=(1-ease(cheek-.008,cheek+.004,z))*ease(1.498,1.514,z)*(1-ease(-.02,.008,y))
        beard=np.maximum(beard,np.exp(-((z-(1.553-.005*ease(.007,.029,x)))/.004)**2)*(1-ease(.026,.039,x)))
        beard*=1-lips
        fibers=np.random.default_rng(52).random((h,w));shade=beard*(12+32*np.square(fibers))
        color-=shade[:,:,None]*[1.08,.82,.57]
        # A tapered undercoat joins the strand mesh continuously at the front.
        # Its geometry uses the same head coordinates and temple curve as the crop.
        sys.path.insert(0,str(root/'Chuck/Scripts'))
        from growth import temple_height
        angle=np.arctan2(x,-.006-y)
        sweep=angle+.020*np.sin((z-1.61)*37)+.009*np.sin(angle*19)
        strand=.5+.5*np.sin(320*sweep+3*np.sin(41*sweep))
        rim=np.array(json.loads((out/'Chuck_CropEdge.json').read_text()))
        edge=np.interp(np.arctan2(pos[:,:,0]+.0005,-.006-y),rim[:,0],rim[:,1],period=2*np.pi)+.0005*strand
        if slot=='Skin':
            # The body UV shares the ear, scalp and arms. Repaint only the exposed
            # crescent between the previous hairline and the new swept crop.
            old=temple_height(angle)
            blend=ease(old-.007,old-.002,z)*(1-ease(edge-.002,edge+.002,z))
            blend*=ease(.012,.046,x)*(1-ease(1.37,1.62,angle))*ease(1.63,1.653,z)
            base=np.array([179,135,110])+noise[:,:,None]
            mix=image*(1-blend[:,:,None])+base*blend[:,:,None]
            image[valid>0]=np.uint8(np.clip(mix,0,255))[valid>0]
            Image.fromarray(image).save(out/'Chuck_Skin.png')
            return
        hair=ease(edge+.0008+.0018*strand,edge+.008+.0022*strand,z)*(1-ease(.089,.108,x))
        silver=ease(.73,1.42,angle)
        dye=np.array([32,30,29])+silver[:,:,None]*[24,26,27]+strand[:,:,None]*15
        color=color*(1-hair[:,:,None])+dye*hair[:,:,None]
    if slot=='Stubble':
        # A soft clipped hairline wraps down toward the ears and around the back.
        temple=ease(.040,.095,x)
        front_line=1.698-.021*temple
        hairline=front_line-.087*ease(-.068,.047,y)
        growth=ease(hairline-.005,hairline+.006,z)
        grain=np.random.default_rng(270).random((h,w))
        color-=growth[:,:,None]*(30+24*grain[:,:,None])*np.array([1.,.76,.53])
    lip_color=(skin+[0,-23,-14])+noise[:,:,None];color=color*(1-.56*lips[:,:,None])+lip_color*(.56*lips[:,:,None])
    # Pad UV islands for filtering without borrowing the old painted beard.
    generated=np.uint8(np.clip(color,0,255));grown=valid.copy()
    for _ in range(6):
        dil=cv2.dilate(grown,np.ones((3,3),np.uint8));sel=(dil>grown)
        g=cv2.blur(generated*grown[:,:,None],(3,3)).astype(float)
        wt=cv2.blur(grown.astype('float32'),(3,3))
        generated[sel]=np.uint8(np.clip(g[sel]/np.maximum(wt[sel,None],.01),0,255));grown=dil
    image[grown>0]=generated[grown>0]
    Image.fromarray(image).save(out/(n+'_'+slot+'.png'))
for name in sys.argv[2:] or ('Al','Chuck'):
    bake(name,'Face','Face.png')
    if name=='Al':bake(name,'Stubble','Stubble.png')
    if name=='Chuck':bake(name,'Skin','Body.png')

# The native eyebrow cards carry their original expression keys. Broaden the
# hair within the existing alpha island and keep a tapered outer third.
brow=np.array(Image.open(root/'Chuck/Textures/Brow.png').convert('RGBA'))
alpha=brow[:,:,3].astype(float);h,w=alpha.shape
yy,xx=np.indices((h,w),dtype=np.float32)
mid=(alpha*yy).sum(0)/np.maximum(1,alpha.sum(0))
width=1.85+.47*(1-np.abs(xx-w/2)/(w/2))
source_y=mid[None,:]+(yy-mid[None,:])/width
mask=cv2.remap(alpha.astype('float32'),xx,source_y.astype('float32'),cv2.INTER_LINEAR)
brow[:,:,3]=np.uint8(mask)
brow[:,:,:3]=np.array([48,37,33])+np.asarray(3*np.sin(xx*1.18+yy*.86),dtype=int)[:,:,None]
Image.fromarray(brow).save(out/'Chuck_Brows.png')
base=np.array(Image.open(root/'Chuck/Textures/CropFiber.png').convert('RGB'),dtype=float)
h,w=base.shape[:2];yy,xx=np.indices((h,w));u=xx/w;v=yy/h
theta=(u-.015)/.455*2*np.pi-np.pi
silver=(ease(.78,1.45,np.abs(theta))*(1-ease(1.84,2.85,np.abs(theta))))*(1-v)**.45
ribbon=np.where(u>=.5,4*np.sin(xx*.15)+6*np.sin(xx*.043+2),0)
color=np.array([42,40,39])+(base-base.mean(axis=(0,1)))*.51
color+=silver[:,:,None]*[24,25,26]+ribbon[:,:,None]
# The bottom edge of the fitted cap occupies v=1 (top of the PNG).
# Staggered stubble in the paint bridges the 3D roots and the bare forehead.
phase=920*u+4*np.sin(u*73+v*11)+21*v
fine=(.5+.5*np.sin(phase))*(.65+.35*np.sin(phase*2.3+2*v))
edge=(1-ease(.003+.013*fine,.038+.038*fine,v))*(u<.495)
scalp=np.array([163,112,86])+fine[:,:,None]*[7,6,5]
color=color*(1-.78*edge[:,:,None])+scalp*(.78*edge[:,:,None])
Image.fromarray(np.uint8(np.clip(color,0,255))).save(out/'Chuck_CropFiber.png')
