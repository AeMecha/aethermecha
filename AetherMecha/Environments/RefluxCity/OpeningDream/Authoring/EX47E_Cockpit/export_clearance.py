"""Export evaluated manufacturing meshes in the same axes as the Unreal articulation."""
import bpy,numpy as np
from tempfile import gettempdir
from pathlib import Path
from mathutils import Vector as V,Matrix
out={}
groups=['Carriage','ShinGuard','Canopy','Monitor','Toe0','Toe1','Toe2','LampPort','GimbalPort','Helmet','HatchCylinderPort','HatchRodPort']
groups += [k+s for k in ('Hand','UpperArm','Gauntlet','Thigh','Foot','Shin') for s in ('Port','Starboard')]
dg=bpy.context.evaluated_depsgraph_get()
for name in groups:
    obj=bpy.data.objects[name];children=[obj,*obj.children_recursive] if name.startswith('Hand') else [obj]
    verts=[];faces=[];materials=[]
    for child in children:
        trans=obj.matrix_world.inverted()@child.matrix_world if child!=obj else Matrix.Identity(4)
        evaluated=child.evaluated_get(dg);m=evaluated.to_mesh();m.calc_loop_triangles()
        offset=len(verts);verts.extend([list(trans@v.co) for v in m.vertices])
        faces.extend([[offset+i for i in p.vertices] for p in m.loop_triangles])
        materials.extend([m.materials[p.material_index].name for p in m.loop_triangles])
        evaluated.to_mesh_clear()
    out[name]=np.array(verts)*[1,-1,1];out[name+'_tri']=np.array(faces,dtype=np.int32)
    for category,labels in {'fluid':{'Coolant','Sleeve'},'armor':{'Porcelain','Stripe'}}.items():
        out[name+'_'+category]=np.isin(materials,list(labels))
    if name=='Carriage':out['cab_rubber']=np.array([m=='Rubber' for m in materials])
cache=Path(gettempdir())/'ex47c';cache.mkdir(parents=True,exist_ok=True)
np.savez(cache/'parts.npz',**out)
