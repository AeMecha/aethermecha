"""Convert all ungraded half-float EXRs with one shared display transform and finish C separately.
Requires OpenEXR, NumPy, SciPy and Pillow. Inputs remain scene-linear in Unreal's working RGB space.
"""
from pathlib import Path
import shutil,json,hashlib
import OpenEXR,numpy as np
from scipy.ndimage import gaussian_filter
from PIL import Image,ImageDraw,ImageFont
raw=Path('/mnt/MECHA/UnrealProjects/AetherMecha/Saved/MovieRenders/MechBay')
out=Path('/mnt/MECHA/AetherMecha/Renders/Research/MechBay')
out.mkdir(parents=True,exist_ok=True)
labels={'A':'Production Lumen','B':'Hardware Lumen','C':'Unreal Path Tracer'}
def data(file):
    e=OpenEXR.File(str(file));ch=e.channels()
    pix=ch['RGBA' if 'RGBA' in ch else 'RGB'].pixels[...,:3]
    assert pix.shape==(1080,1920,3) and np.isfinite(pix).all() and np.ptp(pix)>3
    return pix.astype('f')
def tone(x):
    x=np.maximum(x,0)
    return np.clip((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0,1)
def encode(x):
    v=np.clip(x,0,1)
    return np.where(v<.0031308,12.92*v,1.055*v**(1/2.4)-.055)
def picture(x): return Image.fromarray(np.uint8(np.clip(x,0,1)*255+.5))
def view(x): return picture(encode(tone(x)))
def filehash(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def font(sz):return ImageFont.truetype('/usr/share/fonts/truetype/ibm-plex/IBMPlexSans-Medium.ttf',sz)
def titlebar(sheet,title,sublabel):
    d=ImageDraw.Draw(sheet);d.text((24,10),title,fill='#e3e8ec',font=font(30));d.text((sheet.width-24,20),sublabel,anchor='rt',fill='#a5afb3',font=font(17))
def grid(panels,titles,name):
    w,h=panels[0].size;sheet=Image.new('RGB',((w+8)*len(panels)-8,h+103),'#12171a')
    titlebar(sheet,'EX-47E    /    Maintenance bay',name)
    for i,(p,t) in enumerate(zip(panels,titles)):
        pos=i*(w+8);ImageDraw.Draw(sheet).text((pos+20,64),t,font=font(22),fill='#c7d0d3')
        sheet.paste(p,(pos,103))
    return sheet
linear={};images={}
for key in labels:
    target=out/(key+'_'+labels[key].replace(' ','_')+'.exr')
    source=next((raw/key).glob('*.exr'),None)
    if source:
        shutil.copyfile(source,target)
        assert filehash(source)==filehash(target)
    linear[key]=data(target);images[key]=view(linear[key])
grid(list(images.values()),[k+'   '+v for k,v in labels.items()],'Same exposure and display transform · 1920 × 1080 per panel').save(out/'Rendering_comparison.png')
regions=[('Laminated canopy and sealed edge',(760,125,1220,405)),('Replacement cuff, steel and rubber',(817,340,1277,620)),('Running gear, enamel and floor contact',(597,764,1057,1044))]
sheet=Image.new('RGB',(3*460+2*8,3*(280+42)+101),'#12171a')
titlebar(sheet,'Surface inspection','Native pixels · fixed crops')
for i,(key,lab) in enumerate(labels.items()):
    ImageDraw.Draw(sheet).text((i*468+14,63),key+'   '+lab,font=font(21),fill='#d6dfe1')
for j,(name,xy) in enumerate(regions):
    y=102+j*322;ImageDraw.Draw(sheet).text((16,y),name,font=font(21),fill='#97abb1')
    for i,key in enumerate(labels):sheet.paste(images[key].crop(xy),(468*i,y+33))
sheet.save(out/'Material_crops.png')
x=linear['C'];luma=np.tensordot(x,np.array([.2126,.7152,.0722],np.float32),axes=1)
depth_source=next((raw/'Depth').glob('*.exr'),None)
depth_export=out/'Bay_depth_cm.exr'
if depth_source:
    z=OpenEXR.File(str(depth_source)).channels()['FinalImageMovieRenderQueue_WorldDepth'].pixels
    z=z[...,0] if z.ndim==3 else z
    OpenEXR.File({'compression':OpenEXR.ZIP_COMPRESSION},{'Z':np.ascontiguousarray(z,dtype='float16')}).write(str(depth_export))
z=OpenEXR.File(str(depth_export)).channels()['Z'].pixels.astype('f')
assert z.shape==luma.shape and np.isfinite(z).all()
zmask=np.clip((z-905)/480,0,1);zmask=zmask*zmask*(3-2*zmask)
trans=np.exp(-.084*zmask)
grade=x*trans[...,None]+(1-trans[...,None])*np.array([.010,.023,.035],dtype='f')
cold=np.clip(1-luma/.22,0,1)
grade*=1+cold[...,None]*np.array([-.035,.005,.05],dtype='f')
bright=np.maximum(grade-.65,0);bloom=gaussian_filter(bright,(4.5,4.5,0))*.035+gaussian_filter(bright,(16,16,0))*.015
grade+=bloom*np.array([1.18,.88,.70],dtype='f')
# Blend luminance-preserving highlight compression into the neutral display curve.
y=np.maximum(np.tensordot(grade,[.2126,.7152,.0722],axes=1),.00001).astype('f')
highlight=np.clip((y-.22)/(1.35+y),0,1)*.38
t=tone(grade);tl=np.clip(grade*(tone(y)/y)[...,None],0,1)
v=encode((1-highlight[...,None])*t+highlight[...,None]*tl)
rng=np.random.default_rng(47)
v+=rng.standard_normal(y.shape).astype('f')[...,None]*(.0007+.0014*np.sqrt(np.minimum(y,.35)))[...,None]
comp=picture(v);comp.save(out/'EX47E_Composited.png')
images['C'].save(out/'EX47E_Ungraded_view.png')
grid([images['C'],comp],['C   Neutral display view','C   Finished composite'],'Same path-traced source · 1920 × 1080 per panel').save(out/'Finishing_comparison.png')
