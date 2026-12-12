"""Translucent lacquer, ruby grosgrain, real lettering and the VRoid base face maps."""
import json,math,struct
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
D=Path(__file__).resolve().parents[1];dst=D/'Textures'
vrm=D.parents[1]/'Environments/RefluxCity/TheRuby/VRoidCast/Sample3/Sample3.vrm'
raw=vrm.read_bytes();n=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+n]);bin0=28+n
keys=['Mouth','Sclera','Liner','Lashes','Brows','Iris','EyeLight','Face','EyeExtra','Skin','Dress','Boots','Roots']
for i,key in enumerate(keys):
    m=g['materials'][i];s=m.get('pbrMetallicRoughness',{}).get('baseColorTexture',{}).get('index')
    if s is None:s=g['extensions']['VRM']['materialProperties'][i]['textureProperties'].get('_MainTex')
    if s is None:continue
    view=g['bufferViews'][g['images'][g['textures'][s]['source']]['bufferView']];pos=bin0+view.get('byteOffset',0);(dst/(key+'.png')).write_bytes(raw[pos:pos+view['byteLength']])
# Use the same rose iris on each UV island. The clear catchlight, pupil detail and
# original alpha edges still follow the VRoid eye and blink morphs.
iris=np.array(Image.open(dst/'Iris.png').convert('RGBA'))
template=iris[:,512:,:3].astype(float)
value=template.max(axis=2)
knots=[0,62,105,165,204,233,255]
rose=np.array([(24,6,25),(52,12,50),(104,23,72),(172,52,111),
               (226,87,149),(255,143,186),(255,206,228)])
tinted=np.stack([np.interp(value,knots,column) for column in rose.T],axis=2)
catch=np.clip((template.min(axis=2)-172)/65,0,1)[:,:,None]
tinted=(tinted*(1-catch)+np.array([255,240,247])*catch).round().astype('uint8')
# The two centers on the donor atlas are 508.5 texels apart.
iris[:440,512:,:3]=tinted[:440]
iris[:440,4:512,:3]=tinted[:440,:508]
Image.fromarray(iris).save(dst/'Iris.png')
N=1024;y,x=np.indices((N,N));rng=np.random.default_rng(102)
for key,color in [('Dress',(126,17,43)),('SideSilk',(76,8,27)),('Ribbon',(164,31,55)),('Binding',(52,8,24)),('Gold',(171,111,77)),('Ruby',(153,7,45)),('Roots',(19,42,75)),('Boots',(47,24,33))]:
    grain=rng.normal(0,2,(N,N))+1.4*np.sin(x*math.pi/2+y*.16)*np.sin(y*math.pi/2)
    if key=='Dress':
        # Broken lozenges woven into the garnet ground; preserve broad satin highlights at distance.
        warp=(x+1.32*y)%94;weft=(x-1.32*y)%94
        grain+=5.8*np.exp(-((warp-47)/4.8)**2)+5.8*np.exp(-((weft-47)/4.8)**2)
    if key=='Roots':grain+=5.*np.sin(x*.84+.52*np.sin(y*.014))
    arr=np.array(color)+grain[:,:,None];Image.fromarray(np.uint8(np.clip(arr,0,255))).save(dst/(key+'.png'))
# The donor has printed cyan-to-navy gloves on its body atlas. Keep the original nail beds
# and palm shading; restore warm forearm skin only where the selected arm polygons use it.
skin=np.array(Image.open(dst/'Skin.png').convert('RGBA'));rgb=skin[:,:,:3].astype(float)
cold=np.clip((np.maximum(rgb[:,:,1],rgb[:,:,2])-rgb[:,:,0]-1)/17,0,1)
lum=rgb@np.array([.2126,.7152,.0722]);delta=np.clip((lum-97)*.071,-10,8)
from scipy.ndimage import distance_transform_edt,gaussian_filter
healthy=(rgb[:,:,0]>160)&(rgb[:,:,0]-rgb[:,:,2]>19)&(rgb[:,:,1]>96)&(skin[:,:,3]>230)
distance,nearest=distance_transform_edt(~healthy,return_indices=True)
confidence=gaussian_filter(healthy.astype(float),4)
neighbors=np.stack([gaussian_filter(rgb[:,:,c]*healthy,4)/np.maximum(1e-5,confidence) for c in range(3)],axis=2)
border=neighbors[nearest[0],nearest[1]]
blend=np.exp(-(distance/85)**2)[:,:,None]
tone=np.array([245.,213.,195.])+delta[:,:,None]
tone=tone*(1-blend)+border*blend
skin[:,:,:3]=np.round(rgb*(1-cold[:,:,None])+tone*cold[:,:,None]).clip(0,255).astype('uint8')
Image.fromarray(skin).save(dst/'Arms.png')
from house_badge import draw_badge
draw_badge()
