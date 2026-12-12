"""Bake the scalp, sideburns and beard to both halves of the original avatar's UV seam."""
from pathlib import Path
import numpy as np, cv2, shutil,json,struct
from growth import temple_height, beard_growth
from io import BytesIO
from PIL import Image
from scipy import ndimage
root=Path(__file__).resolve().parents[1];dst=root/'Textures'
base=root.parent/'Jay/ReferenceEdition/Textures'
rng=np.random.default_rng(5439)
for name in ['Brow','Mouth','Iris','EyeLight','Sclera','Lashes','Liner','EyeRim','Lapel','Shell','Shell_Normal','Binding','Metal','Rivets','Webbing','Shirt','BootHide','Sole','TrouserWeave']:
 im=Image.open(base/(name+'.png')).convert('RGBA');arr=np.array(im).astype(float)
 if name=='Iris':
  lum=arr[:,:,:3].mean(2);arr[:,:,:3]=np.stack((lum*.80+5,lum*.91+6,lum*.99+8),2)
 if name=='Shell':arr[:,:,:3]=np.repeat((arr[:,:,:3].mean(2)*.68)[:,:,None],3,axis=2)*[.94,.97,1.]
 if name=='Brow':arr[:,:,:3]=[50,41,36];arr[:,:,3]=cv2.dilate(arr[:,:,3],np.ones((4,4),np.uint8))
 Image.fromarray(arr.clip(0,255).astype('uint8')).save(dst/(name+'.png'))
packed=(root.parent/'Jay/ReferenceEdition/Base/HairSample_Male.vrm').read_bytes()
jlen=struct.unpack_from('<I',packed,12)[0];gltf=json.loads(packed[20:20+jlen])
def skin_paint(slot):
 mid=gltf['materials'][slot]['pbrMetallicRoughness']['baseColorTexture']['index']
 idx=gltf['textures'][mid]['source'];view=gltf['bufferViews'][gltf['images'][idx]['bufferView']]
 start=28+jlen+view.get('byteOffset',0)
 return np.asarray(Image.open(BytesIO(packed[start:start+view['byteLength']])).convert('RGB').resize((N,N),Image.Resampling.BICUBIC),dtype='f')
for n in ('Face','Body'):
 mesh=np.load('/tmp/rubyprime/'+n+'uv.npz');xyz=mesh['xyz'].reshape(-1,3,3);N=1536
 uv=(mesh['uv']*[1,-1]+[0,1]).reshape(-1,3,2)*(N-1);pos=np.zeros((N,N,3),'f');valid=np.zeros((N,N),'?')
 for tri,p in zip(uv,xyz):
  lo=np.maximum(0,np.floor(tri.min(0)).astype(int));hi=np.minimum(N-1,np.ceil(tri.max(0)).astype(int))
  x0,y0=lo;x1,y1=hi
  if x1<x0 or y1<y0:continue
  a,b,c=tri;det=(b-a)[0]*(c-a)[1]-(b-a)[1]*(c-a)[0]
  if abs(det)<1.e-8:continue
  yy,xx=np.ogrid[y0:y1+1,x0:x1+1];s=((xx-a[0])*(c-a)[1]-(yy-a[1])*(c-a)[0])/det;t=((b-a)[0]*(yy-a[1])-(b-a)[1]*(xx-a[0]))/det
  m=(s>=-.001)&(t>=-.001)&(s+t<=1.001)
  pos[y0:y1+1,x0:x1+1][m]=(p[0]+s[...,None]*(p[1]-p[0])+t[...,None]*(p[2]-p[0]))[m];valid[y0:y1+1,x0:x1+1]|=m
 _,idx=ndimage.distance_transform_edt(~valid,return_indices=True);pos=pos[idx[0],idx[1]];x,y,z=pos.transpose(2,0,1);ax=abs(x)
 def sm(a,b,v):
  w=np.clip((v-a)/(b-a),0,1);return w*w*(3-2*w)
 def bell(c,w):return np.exp(-c*c/(w*w))
 a=np.arctan2(ax,-y-.006)
 hairline=temple_height(np.arctan2(x,-y-.006))
 band=sm(hairline-.0038,hairline+.0038+.00085*np.sin(470*x),z)
 ear=sm(.081,.099,ax)*sm(-.026,-.002,y)*(1-sm(1.629,1.641,z))
 band *= 1-ear
 beard=beard_growth(x,y,z)
 rng2=np.random.default_rng(183 if n=='Face' else 132);grain=rng2.normal(0,1,(N,N));patch=ndimage.gaussian_filter(grain,2.4)*8
 color=np.empty((N,N,3),'f');color[:]=[180,137,113]
 if n=='Face':
  paint=skin_paint(5);zone=(1-sm(.86,1.55,a))*sm(.027,.075,-y)*(1-sm(1.649,1.695,z))
  color+=np.clip(paint-np.array([244,220,195]),-120,28)*zone[:,:,None]*.83
 tint=2.1*grain+2.8*patch-7*bell(z-1.586,.009)*bell(ax-.041,.033)*sm(.02,.08,-y)
 for k,line in enumerate([1.640,1.655,1.669]):
  line+=.005*(ax/.085)**2+.0012*np.sin(80*x+k)
  tint-=8*bell(z-line,.00074)*bell(ax,.066)*sm(.02,.07,-y)
 for ang in (-.34,0,.35):
  tint-=8*bell(z-1.602-ang*(ax-.069),.0008)*bell(ax-.077,.014)*sm(.02,.06,-y)
 tint-=9*bell(ax-(.018+(1.569-z)*.41),.0026)*bell(z-1.55,.016)*sm(.045,.075,-y)
 nostril=bell(ax-.012,.0045)*bell(z-1.567,.0019)*sm(.075,.11,-y)
 lip=bell(z-(1.544+.002*np.cos(140*x)),.0037)*bell(x,.023)*sm(.070,.096,-y)
 color+=tint[:,:,None]-nostril[:,:,None]*np.array([61,57,51])-lip[:,:,None]*np.array([8,29,23])
 # Undercoat gives the cropped fibers a continuous base at game-camera distances.
 st=.30*beard*np.clip(.64+.22*sm(-1.,1.35,grain)+.06*patch,.49,.97)
 gray=sm(.38,1.40,grain+patch*.25)
 salt=np.array([58,53,49])[None,None,:]+gray[:,:,None]*39
 # A razor-close stipple: visible skin between follicles and a feathered temple.
 cut=sm(hairline-.009,hairline+.011,z)*(1-ear)
 dots=sm(.69,1.55,grain+.28*patch)
 hair=cut*(.095+.26*dots+.020*sm(-.8,.8,patch))
 for opacity,dye in ((st,salt),(hair,np.array([57,53,53])[None,None,:]+gray[:,:,None]*12)):
  color=color*(1-opacity[:,:,None])+opacity[:,:,None]*dye
 Image.fromarray(color.clip(0,255).astype('uint8')).save(dst/(n+'.png'))
for key,c in {'Bronze':(99,72,48),'Cyan':(64,219,239),'Amber':(255,140,52),'Undershirt':(83,80,79),'Grille':(48,46,46)}.items():
 im=52 if key=='Grille' else 96;y,x=np.indices((im,im));arr=np.array(c)+np.round(2*np.sin(x*np.pi/2)+1.5*np.cos(y*np.pi/2))[:,:,None]
 if key=='Grille':arr+=(-22*((x%5<2)&(y%5<2)))[:,:,None]
 Image.fromarray(arr.clip(0,255).astype('uint8')).save(dst/(key+'.png'))

# Two directional fiber swatches per map. The left half carries the undercoat and
# the right provides a range of cool gray or pepper tones for individual bundles.
for name,base_color in [('CropFiber',[51,48,44]),('BeardFiber',[62,58,56])]:
 size=768
 v,u=np.mgrid[:size,:size]/size
 wave=u+.0055*np.sin(2*np.pi*(v+u*3))+.0023*np.sin(2*np.pi*(v*2-u*8))
 grains=np.sin(2*np.pi*wave*180)*.48+np.sin(2*np.pi*wave*77+.7)*.31+np.cos(2*np.pi*wave*31)*.21
 broad=np.sin(2*np.pi*wave*8)*2+np.cos(2*np.pi*wave*21)*2
 variation=14*grains+broad+rng.normal(0,1.5,(size,size))
 variation += np.where(u>=.50, (u-.50)*(75. if name=='CropFiber' else 88.)-10., 0.)
 rgb=np.asarray(base_color)+variation[:,:,None]
 Image.fromarray(np.uint8(np.clip(rgb,0,255))).save(dst/(name+'.png'))

# Desaturated graphite-gray coverall with a fine cotton twill and subdued seams.
for name,c in [('Coverall',(79,82,84)),('CoverallTrim',(68,71,73)),('TrouserWeave',(77,80,82))]:
 size=768; yy,xx=np.indices((size,size));weave=2.1*np.sin(2*np.pi*((xx+2*yy)%9)/9)+1.8*np.cos(xx*np.pi/2)+1.5*np.sin(yy*np.pi/2)
 wear=ndimage.gaussian_filter(rng.normal(size=(size,size)),16)*46
 value=weave+rng.normal(0,1.4,(size,size))+wear
 Image.fromarray(np.uint8(np.clip(np.asarray(c)+value[:,:,None],0,255))).save(dst/(name+'.png'))
Image.new('RGB',(32,32),(12,13,14)).save(dst/'Acetate.png')

# UV projected onto the original bald head. Scalp skin is visible through the
# dark follicle field; the hairline is a density gradient, with no raised rim.
from PIL import ImageDraw,ImageFont
height,width=1024,2048; y,x=np.indices((height,width));theta=(x/width)*np.pi*2-np.pi;z=1.50+.30*(1-y/height)
line=temple_height(theta)+.009+ .004*np.cos(3*theta)
fade=np.clip((z-line+.014)/.036,0,1);fade=fade*fade*(3-2*fade)
skin=np.array([180,137,113]);low=rng.normal(0,1,(height,width));patch=ndimage.gaussian_filter(low,10)*24
follicles=np.where(low>.67,.80,np.where(low>.19,.40,.08))
short=fade*(.27+.48*follicles+.007*patch)
rgb=skin*(1-short[:,:,None])+np.array([47,44,43])*short[:,:,None]+(low*2.2)[:,:,None]
Image.fromarray(np.uint8(np.clip(rgb,0,255))).save(dst/'Stubble.png')
im=Image.new('RGB',(512,146),(42,47,48));draw=ImageDraw.Draw(im)
draw.rounded_rectangle((8,8,504,138),radius=12,outline=(143,134,108),width=4)
font=ImageFont.truetype('/usr/share/fonts/truetype/ibm-plex/IBMPlexMono-SemiBold.ttf',67)
draw.text((26,18),'AL / TECH',fill=(182,171,144),font=font);im.save(dst/'ServicePatch.png')

# Draw from the actual house marquee. Keep the pink stone and its facet cuts,
# then set the club name beside it in cream embroidery on black canvas.
ruby=root.parents[1]/'Environments/RefluxCity/TheRuby'
orig=Image.open(ruby/'T_TheRuby_DistrictMarquee.png').convert('RGB');mark=orig.crop((89,182,436,511))
pix=np.asarray(mark).astype(float);mask=np.minimum(255,np.maximum(0,(pix[:,:,0]-pix[:,:,1]-16)*1.45)).astype('uint8')
badge=Image.new('RGB',(900,405),(22,25,28));d=ImageDraw.Draw(badge);d.rounded_rectangle((10,11,888,394),22,outline=(86,83,78),width=4)
mask=Image.fromarray(mask).resize((270,257),Image.Resampling.LANCZOS)
badge.paste((194,48,72),(37,75,307,332),mask)
froot=Path('/usr/share/fonts/truetype/ibm-plex')
d.text((325,54),'THE',font=ImageFont.truetype(str(froot/'IBMPlexMono-SemiBold.ttf'),67),fill=(179,165,148))
d.text((315,117),'RUBY',font=ImageFont.truetype(str(froot/'IBMPlexMono-SemiBold.ttf'),151),fill=(217,204,180))
d.line((331,301,829,301),fill=(153,49,63),width=5);d.text((331,319),'REFLUX   /   SERVICE',font=ImageFont.truetype(str(froot/'IBMPlexMono-Regular.ttf'),32),fill=(166,153,141))
badge.save(dst/'RubyMark.png')
for name,c in [('ClubShell',(28,31,34)),('ShellWelt',(36,38,39))]:
 size=768;y,x=np.indices((size,size));grain=rng.normal(0,1.45,(size,size))
 tex=2.8*np.sin(2*np.pi*((x+2*y)%9)/9)+1.2*np.cos(y*np.pi/2)+grain+ndimage.gaussian_filter(grain,8)*13
 Image.fromarray(np.uint8(np.clip(np.asarray(c)+tex[:,:,None],0,255))).save(dst/(name+'.png'))
