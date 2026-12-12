"""Bake the lower-body channels in surface space so the lines stay continuous at UV seams."""
from pathlib import Path
import cv2, numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import maximum_filter, gaussian_filter,distance_transform_edt
from PIL import Image
root=Path(__file__).resolve().parents[1]/'Source'
def raster(v,tri,screen,shape,callback):
 for i,ids in enumerate(tri):
  a,b,c=screen[i];u=b-a;w=c-a;den=u[0]*w[1]-u[1]*w[0]
  if abs(den)<1e-6:continue
  x,y=np.maximum(0,np.floor(np.min(screen[i],axis=0))).astype(int);X,Y=np.minimum(np.array(shape[::-1])-1,np.ceil(np.max(screen[i],axis=0))).astype(int)
  if X<x or Y<y:continue
  yy,xx=np.mgrid[y:Y+1,x:X+1];dx=xx-a[0];dy=yy-a[1]
  s=(dx*w[1]-dy*w[0])/den;t=(u[0]*dy-u[1]*dx)/den;ok=(s>=-.001)&(t>=-.001)&(s+t<=1.001)
  if not ok.any():continue
  p=v[ids[0]]+s[ok,None]*(v[ids[1]]-v[ids[0]])+t[ok,None]*(v[ids[2]]-v[ids[0]])
  callback(yy[ok],xx[ok],p)
def lowerbody():
 d=np.load(root/'skin_paths.npz');v,tri,uv=d['p'],d['tri'],d['uv']
 mask=np.asarray(Image.open(root.parents[1]/'Source/Woodland/MidnightBodyVeins.png').convert('RGB'))
 h,w=mask.shape[:2];screen=uv.copy();screen[:,:,1]=1-uv[:,:,1];screen=screen*[w,h]-.5
 field=np.zeros((h,w),np.float32);tree=cKDTree(d['paths']);width=d['widths']
 def paint(y,x,p):
  dist,j=tree.query(p);sig=width[j]
  val=.88*np.exp(-.85*(dist/sig)**2)+.11*np.exp(-.38*(dist/(sig*2))**2)
  field[y,x]=np.maximum(field[y,x],val)
 sel=v[tri,2].min(axis=1)<.90
 raster(v,tri[sel],screen[sel],(h,w),paint)
 field=np.maximum(field,gaussian_filter(maximum_filter(field,3),.70)*.67)
 rgb=field[:,:,None]*np.array([.86,.179,.009],dtype=np.float32)
 encoded=(np.where(rgb<.0031308,12.92*rgb,1.055*np.power(rgb,1/2.4)-.055)*255+.5).astype('uint8')
 Image.fromarray(np.maximum(encoded,mask)).save(root/'T_TidalBodyVeins.png')
def face():
 d=np.load(root/'face_collision_mesh.npz');v=d['v']*[100,-100,100];tri=d['tr']
 zz,xx=np.mgrid[0:237,0:185];grid=np.full(xx.shape,-100,np.float32)
 screen=np.stack(((v[:,0]+11.5)*8,(v[:,2]-136)*8),axis=1)
 def depth(y,x,p):np.maximum.at(grid,(y,x),p[:,1])
 raster(v,tri,screen[tri],grid.shape,depth)
 good=grid>-50;inds=distance_transform_edt(~good,return_distances=False,return_indices=True)
 depth=gaussian_filter(grid[tuple(inds)],1.25)
 # Only the front of the face bounded by the actual skin silhouette, including a small exterior feather.
 dist=distance_transform_edt(~good)
 np.stack([depth,np.clip(1-dist/4,0,1)],axis=-1).astype('<f4').tofile(root/'face_clearance.bin')
if __name__=='__main__':lowerbody();face()
