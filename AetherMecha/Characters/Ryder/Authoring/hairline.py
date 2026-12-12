"""Match the scalp paint to Ryder's clipper taper on both sides of the VRoid UV seam."""
from pathlib import Path
import tempfile,subprocess,sys
import numpy as np
from PIL import Image
from scipy import ndimage
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parents[1]/'Chuck/Scripts'))
from growth import temple_height
def smooth(low,high,v):
    k=np.clip((v-low)/(high-low),0,1);return k*k*(3-2*k)
def bake(dst):
    with tempfile.TemporaryDirectory(prefix='ryder-scalp-') as temp:
        # The rig's two skin islands have distinct UV charts.
        root=Path(temp);script=root/'uv.py';script.write_text('''import bpy,numpy as np,sys
from pathlib import Path
out=Path(sys.argv[-1])
for name,mat in [('Face','Chuck_Face'),('Body','Chuck_Skin')]:
 o=bpy.data.objects[name];mesh=o.data;mesh.calc_loop_triangles();uv=mesh.uv_layers.active
 rows=[(list(o.matrix_world@mesh.vertices[i].co),list(uv.data[l].uv)) for t in mesh.loop_triangles if mesh.materials[t.material_index].name==mat for i,l in zip(t.vertices,t.loops)]
 np.savez(out/(name+'.npz'),xyz=np.array([x[0] for x in rows]),uv=np.array([x[1] for x in rows]))
''')
        subprocess.run(['/snap/bin/blender','-b',str(D.parents[1]/'Chuck/Chuck.blend'),'-t','3','--python-exit-code','1','-P',str(script),'--',temp],check=True,stdout=subprocess.DEVNULL)
        for name in ('Face','Body'):
            m=np.load(root/(name+'.npz'));img=np.array(Image.open(dst/(name+'.png')).convert('RGBA'));N=img.shape[0]
            pmap=np.zeros((N,N,3),'f');mask=np.zeros((N,N),bool)
            for tri,points in zip((m['uv']*[1,-1]+[0,1]).reshape(-1,3,2)*(N-1),m['xyz'].reshape(-1,3,3)):
                lo=np.maximum(0,np.floor(tri.min(0)).astype(int));hi=np.minimum(N-1,np.ceil(tri.max(0)).astype(int));x0,y0=lo;x1,y1=hi
                if x1<x0 or y1<y0:continue
                a,b,c=tri;v=b-a;w=c-a;det=v[0]*w[1]-v[1]*w[0]
                if abs(det)<1e-8:continue
                yy,xx=np.ogrid[y0:y1+1,x0:x1+1];s=((xx-a[0])*w[1]-(yy-a[1])*w[0])/det;t=(v[0]*(yy-a[1])-v[1]*(xx-a[0]))/det;inside=(s>=-.001)&(t>=-.001)&(s+t<=1.001)
                pmap[y0:y1+1,x0:x1+1][inside]=(points[0]+s[...,None]*(points[1]-points[0])+t[...,None]*(points[2]-points[0]))[inside];mask[y0:y1+1,x0:x1+1]|=inside
            _,index=ndimage.distance_transform_edt(~mask,return_indices=True);x,y,z=pmap[index[0],index[1]].transpose(2,0,1)
            ang=np.arctan2(x,-y-.006)
            line=np.interp(abs(ang),[0,.3,.68,1.,1.22,1.40,1.63,1.92,2.28,np.pi],[1.675,1.680,1.674,1.652,1.603,1.631,1.643,1.625,1.59,1.573])+.0036
            area=smooth(-.010,-.005,z-np.minimum(line,temple_height(ang)))*(1-smooth(.096,.112,abs(x))*(1-smooth(1.630,1.643,z)))
            noise=np.random.default_rng(837 if name=='Face' else 179).normal(size=(N,N))
            fade=smooth(-.0032,.006,z-line+noise*.00058);skin=np.array([202.,147.,113.])+noise[:,:,None]*2.3
            rootcol=np.array([88.,61.,48.])+noise[:,:,None]*8.2;paint=skin+(rootcol-skin)*fade[:,:,None]
            img[:,:,:3]=np.uint8(np.clip(img[:,:,:3]*(1-area[:,:,None])+paint*area[:,:,None],0,255))
            Image.fromarray(img).save(dst/(name+'.png'))
