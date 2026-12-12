"""Grade the project's VRoid face and eye maps for the switchboard and grille portraits."""
from pathlib import Path
from io import BytesIO
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
from relief_refuge_vrm import Model

out=Path(__file__).resolve().parents[1]/'Source/Relief'
source=Model('Sample2')
def rgba(i):return Image.open(BytesIO(source.image(i))).convert('RGBA')
raw=np.array(rgba(7))
color=raw[:,:,:3]/255.
luma=color@np.array([.23,.62,.15])
# Retain the nose shadow and lid washes already painted for the matching mesh.
skin=np.array([36.,30.,36.])+luma[:,:,None]**1.6*[190.,183.,179.]
skin+=(color-luma[:,:,None])*[71.,44.,41.]
h,w=luma.shape
fractures=Image.new('L',(w,h));pen=ImageDraw.Draw(fractures);rng=np.random.default_rng(9417)
for u,v,alpha in ((.40,.22,1.1),(.60,.24,1.9),(.63,.69,-1.0),(.36,.65,-2.0),(.48,.23,1.12)):
    pt=np.array([w*u,h*v]);line=[tuple(pt)]
    for i in range(34):
        alpha+=rng.normal(0,.22);pt+=rng.uniform(1.3,4.3)*np.array([np.cos(alpha),np.sin(alpha)]);line.append(tuple(pt))
        if i in (14,26):
            direction=alpha-.8;sub=[tuple(pt)];end=pt.copy()
            for _ in range(6):
                direction+=rng.normal(0,.21);end+=2.4*np.array([np.cos(direction),np.sin(direction)]);sub.append(tuple(end))
            pen.line(sub,fill=115,width=1)
    pen.line(line,fill=140,width=2)
mask=np.array(fractures.filter(ImageFilter.GaussianBlur(.6)))/255.
skin-=mask[:,:,None]*[50,48,42]
# Transfer the tear's distance onto the actual face UVs. A cooler, uneven rim
# and a few hairline branches tie the cheek to the exposed orbital bone.
from relief_refuge_vrm import xyz
from relief_revenant_face import margin
prim=next(p for p in source.g['meshes'][0]['primitives'] if p['material']==7)
attr=prim['attributes']
positions=xyz(source.acc(attr['POSITION']))*100
texcoords=source.acc(attr['TEXCOORD_0'])*[w-1,h-1]
field=margin(positions)
triangles=source.acc(prim['indices']).reshape(-1,3)
rim=Image.new('L',(w,h));brush=ImageDraw.Draw(rim)
for ids in triangles:
    if positions[ids,1].mean() < 1.8:continue
    dist=field[ids].mean()
    strength=np.exp(-max(0.,dist)/.85)*(.77+.20*np.sin(positions[ids,2].mean()*2.3))
    if strength>.004:
        brush.polygon([tuple(v) for v in texcoords[ids]],fill=int(255*strength))
vein=Image.new('L',(w,h));brush=ImageDraw.Draw(vein)
for height,length in [(119.4,38),(121.5,22),(123.6,33),(127.6,20),(129.7,36),(131.8,28)]:
    ids=np.where((positions[:,1]>3.) & (field>0))[0]
    i=ids[np.argmin(abs(field[ids]-.24)+1.6*abs(positions[ids,2]-height))]
    pt=texcoords[i].copy()
    cheek_point=positions[i]+[-1.6,0.,0.]
    near=ids[np.argmin(np.linalg.norm(positions[ids]-cheek_point,axis=1))]
    direction=-1 if texcoords[near,0]<pt[0] else 1
    line=[tuple(pt)]
    for j in range(length):
        pt+=np.array([direction*rng.uniform(.55,1.5),rng.normal(.30,.72)])
        line.append(tuple(pt))
        if j in (8,16):
            branch=pt.copy();points=[tuple(branch)]
            for k in range(7):
                branch+=[direction*rng.uniform(.3,.9),rng.uniform(.35,1.6)];points.append(tuple(branch))
            brush.line(points,fill=95,width=1)
    brush.line(line,fill=150,width=2)
edge=np.array(rim.filter(ImageFilter.GaussianBlur(3.0)))/255.
breaks=np.array(vein.filter(ImageFilter.GaussianBlur(.56)))/255.
noise=Image.fromarray(rng.integers(0,256,(92,92),dtype=np.uint8)).resize((w,h),Image.Resampling.BICUBIC)
mottle=np.array(noise)/255.
skin=skin*.94+(mottle-.5)[:,:,None]*[3.8,4.2,4.6]
skin-=edge[:,:,None]*(.67+mottle[:,:,None]*.55)*[76.,85.,81.]
skin-=breaks[:,:,None]*[61.,68.,62.]
Image.fromarray(np.uint8(np.clip(skin,0,255))).save(out/'T_Revenant_Portrait.png')
for slot,label in [(1,'Sclera'),(5,'MilkIris'),(6,'Catchlight')]:
    atlas=np.array(rgba(slot));v=atlas[:,:,:3].astype(float)@np.array([.2126,.7152,.0722])/255
    if slot==5:
        iris=np.interp(v,[0,.05,.12,.21,.32,.5,.75,1],[.045,.09,.23,.48,.74,.87,.96,.99])
        atlas[:,:,:3]=(iris[:,:,None]*[240,245,252]).astype('uint8')
    elif slot==1:atlas[:,:,:3]=((.32+.64*v[:,:,None])*[211,218,225]).astype('uint8')
    else:
        atlas[:,:,:3]=[229,236,246];atlas[:,:,3]=(atlas[:,:,3]*.8).astype('uint8')
    Image.fromarray(atlas).save(out/('T_Revenant_'+label+'.png'))
w,h=rgba(2).size
ink=Image.new('RGBA',(w,3*h))
for col in range(2,5):
    glyph=np.array(rgba(col))
    glyph[:,:,:3]=[35,29,36] if col==2 else ([37,30,37] if col==3 else [65,57,67])
    ink.paste(Image.fromarray(glyph),(0,(col-2)*h))
ink.save(out/'T_Revenant_Liner.png')

