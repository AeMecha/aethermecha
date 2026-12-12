"""Compare manufactured envelopes and the actual centreline of the closed glass."""
from pathlib import Path
import bpy,numpy as np,json,os
s=bpy.context.scene;s.frame_set(820)
def verts(name,materials=None):
    m=bpy.data.objects[name].data
    ids={i for face in m.polygons if not materials or m.materials[face.material_index].name in materials for i in face.vertices}
    return np.array([m.vertices[i].co[:] for i in ids])
v=verts('Carriage');shoulders=v[(v[:,2]>1.16)&(v[:,2]<1.53)]
metrics={'Shoulder span':float(np.ptp(shoulders[:,0]))}
for key,near,far in [('UpperArm',-.65,-.21),('Gauntlet',-.68,-.24),('Hand',-.18,-.07),('Thigh',-.63,-.22),('Shin',-.67,-.22),('Foot',-.05,.18)]:
    a=verts(key+'Port');a=a[(a[:,2]>near)&(a[:,2]<far)]
    metrics[key+' width']=float(np.ptp(a[:,0]));metrics[key+' depth']=float(np.ptp(a[:,1]))
v=verts('Canopy',{'Windshield'});line=v[abs(v[:,0])<1e-4];cab=bpy.data.objects['Carriage'].matrix_world.inverted()@bpy.data.objects['Canopy'].matrix_world
from mathutils import Vector
line=np.array([(cab@Vector(p))[:] for p in line]);line=line[line[:,2].argsort()]
depth={k:float(np.interp(z,line[:,2],line[:,1])) for k,z in [('Brow',1.46),('Eye',1.295),('Chest',1.04),('Knee',.56),('Sill',.157)]}
print('EX47 METRICS',metrics,depth)
out=Path(__file__).resolve().parents[2]/'Source/EX47E_Industrial'
(out/(os.environ['EX47_METRIC_FILE']+'.json')).write_text(json.dumps({'envelopes_m':metrics,'profile_m':depth},indent=2)+'\n')
