"""Extend the original subdermal network along the ear helix and cheek in bind-pose space."""
from pathlib import Path
import sys
import cv2
import numpy as np
from PIL import Image
out=Path(__file__).resolve().parents[2]/'Source/KilnFoundry'
skin=Path('/mnt/MECHA/AetherMecha/Characters/Lhaeira/Textures')
w=h=2048
for name in ['Face','Body']:
    original=np.asarray(Image.open(skin/(name+'Veins.png')).convert('L'),dtype='f')
    original/=max(original.max(),1.)
    if name=='Face':
        model=np.load(Path(sys.argv[1])/'LH_Face.npz')
        # Sample an anatomical X/Z field identically on both sides of UV seams.
        field=np.zeros((1740,1720),np.uint8);scale=4000
        def branch(points,width,value,side):
            pts=np.array([[860+side*x*scale,(1.67-z)*scale] for x,z in points])
            cv2.polylines(field,[np.int32(pts*16)],False,value,int(width),cv2.LINE_AA,shift=4)
        for side in [-1,1]:
            dz=.0018 if side==1 else -.0008
            branch([(.100,1.480),(.119,1.485),(.136,1.493),(.144,1.495),(.157,1.504+dz),(.176,1.511+dz)],4,235,side)
            branch([(.132,1.491),(.143,1.490),(.155,1.493),(.162,1.499+dz)],2,172,side)
            branch([(.153,1.501+dz),(.154,1.507+dz),(.161,1.512+dz)],2,143,side)
            branch([(.062,1.454),(.054,1.450),(.047,1.450+dz),(.042,1.447+dz),(.037,1.444+dz),(.031,1.444+dz)],4,195,side)
            branch([(.048,1.451+dz),(.045,1.455+dz),(.039,1.457+dz)],2,138,side)
        extra=np.zeros((h,w),np.uint8);fz=cv2.GaussianBlur(field,(0,0),1.25)
        for xyz,uv in zip(model['xyz'],model['uv']):
            dest=np.float32(uv*[w,-h]+[-.5,h-.5]);x,y,ww,hh=cv2.boundingRect(dest)
            if ww<2 or hh<2:continue
            src=np.float32(np.column_stack((860+xyz[:,0]*scale,(1.67-xyz[:,2])*scale)))
            M=cv2.getAffineTransform(dest-np.float32([x,y]),src)
            sub=cv2.warpAffine(fz,M,(ww,hh),flags=cv2.WARP_INVERSE_MAP|cv2.INTER_LINEAR)
            tri=np.zeros_like(sub);cv2.fillConvexPoly(tri,np.int32((dest-[x,y])*16),255,shift=4)
            y1=max(0,y);x1=max(0,x);y2=min(h,y+hh);x2=min(w,x+ww)
            if y1>=y2 or x1>=x2:continue
            area=extra[y1:y2,x1:x2]
            np.maximum(area,(sub*(tri!=0))[y1-y:y2-y,x1-x:x2-x],out=area)
        original=np.maximum(original,extra.astype('f')/255.)
    width=3 if name=='Face' else 4
    core=cv2.dilate(original,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(width,width)))
    inner=cv2.GaussianBlur(core,(0,0),1.45 if name=='Face' else 1.75)
    outer=cv2.GaussianBlur(core,(0,0),4.7 if name=='Face' else 5.9)
    rgb=(np.power(core,1.25)[...,None]*[.66,.118,.007]+inner[...,None]*[.21,.027,.001]+outer[...,None]*[.12,.012,.0004])
    rgb=np.clip(rgb,0,1)
    rgb=np.where(rgb<=.0031308,12.92*rgb,1.055*rgb**(1/2.4)-.055)
    Image.fromarray(np.uint8(rgb*255+.5)).save(out/('T_Foundry_'+name+'Veins.png'))
