"""Use the identical clean facial UV pass only in the younger perioral area."""
from pathlib import Path
import io,struct,json,shutil
import numpy as np
from PIL import Image,ImageFilter
root=Path(__file__).resolve().parents[1]
ref=root.parent/'ReferenceEdition'
dst=root/'Textures'
for name in ('Brow','Iris','Mouth','Liner','Lashes','EyeLight','Sclera','EyeRim','Hair','Lock','Neck'):
 shutil.copyfile(ref/'Textures'/(name+'.png'),dst/(name+'.png'))
aged=Image.open(ref/'Textures/FaceAdult.png').convert('RGBA')
clean=Image.open(ref/'Base/JayUV/T_Jay_Face.png').convert('RGBA').resize(aged.size,Image.Resampling.LANCZOS)
w,h=aged.size
y,x=np.ogrid[0:h,0:w]
radius=(((x/w-.5)/.262)**2+((y/h-.753)/.138)**2)**.5
mask=np.clip((1.24-radius)/.28,0,1)
mask=mask*mask*(3-2*mask)
face_map=Image.composite(clean,aged,Image.fromarray(np.uint8(mask*255)))
face_map.save(dst/'YoungerFace.png')
# Check the authored texture against the same UV pixels of the clean source.
patch=radius<.94
assert np.array_equal(np.asarray(face_map)[patch],np.asarray(clean)[patch])
assert np.array_equal(np.asarray(face_map)[radius>1.25],np.asarray(aged)[radius>1.25])
raw=(ref/'Base/HairSample_Male.vrm').read_bytes()
n=struct.unpack_from('<I',raw,12)[0]; doc=json.loads(raw[20:20+n]); buf=raw[28+n:]
def original(i):
 v=doc['bufferViews'][doc['images'][i]['bufferView']];o=v.get('byteOffset',0)
 return Image.open(io.BytesIO(buf[o:o+v['byteLength']])).convert('RGB')
# The original trouser islands carry pocket and crease placement. Redye the fabric,
# remove the belt colour at the top, then lay a low-contrast diagonal cotton twill across it.
im=original(18).resize((1536,1536),Image.Resampling.LANCZOS)
val=np.array(im,dtype='f').mean(2)
Y,X=np.mgrid[0:1536,0:1536];rng=np.random.default_rng(824)
variation=np.clip((val-37)*.86,-35,41)
variation=np.where(Y<146,1.2*np.sin(X/83),variation)
yarn=2.15*np.cos((2*X+Y)*2*np.pi/8)+1.40*np.sin((X+3*Y)*2*np.pi/11)+rng.normal(0,1.0,val.shape)
fade=4*np.sin(X/48+np.cos(Y/112))+.9*np.cos(Y/25)
rgb=np.array([125,157,183])[None,None,:]+(variation+fade+yarn)[:,:,None]*[.94,.88,.78]
def save(n,a):Image.fromarray(np.uint8(np.clip(a,0,255))).save(dst/(n+'.png'),compress_level=5)
save('WashedDenim',rgb)
def normal(n,heights,strength):
 dx=(np.roll(heights,-1,1)-np.roll(heights,1,1))*strength
 dy=(np.roll(heights,-1,0)-np.roll(heights,1,0))*strength
 vec=np.stack([-dx,dy,np.ones_like(dx)],axis=-1); vec/=np.linalg.norm(vec,axis=2)[:,:,None];save(n,127.5+127.5*vec)
normal('WashedDenim_Normal',yarn,.028)
Y,X=np.mgrid[:512,:512]
weave=np.sin(2*np.pi*(X/5+Y/11))+.60*np.cos(Y*2*np.pi/5)+rng.normal(0,.61,X.shape)
for name,col,amp in [('Cotton',[32,32,33],1.25),('CrewRib',[31,31,32],1.7),('Canvas',[39,38,38],2.1),('Rubber',[30,29,29],.4),('Elastic',[26,25,26],1.3),('IndigoSeam',[96,126,149],1.8),('Stitch',[145,157,156],1.2)]:
 d=weave if name not in ('CrewRib','Elastic') else np.cos(2*np.pi*X/8)*2.9+weave*.3
 save(name,np.array(col)+amp*d[:,:,None])
normal('Cotton_Normal',weave,.018)
# A repeatable recessed diamond pattern in the black rubber underside.
Y,X=np.mgrid[:384,:384]/384
a=np.abs((5*X+5*Y+.5)%1-.5);b=np.abs((5*X-5*Y+.5)%1-.5)
ridge=np.clip((.15-np.minimum(a,b))/.055,0,1)
save('Tread',np.repeat((21+10*ridge)[:,:,None],3,axis=2))
normal('Tread_Normal',ridge,1.7)
