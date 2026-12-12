import bpy,numpy as np
from pathlib import Path
import sys
folder=Path(sys.argv[sys.argv.index('--')+1])
for key in ['LH_Face','LH_Body']:
    pts=[];coords=[]
    for o in bpy.context.scene.objects:
        if o.type!='MESH' or key not in o.data.materials:continue
        m=o.data;m.calc_loop_triangles();idx=m.materials.find(key);uv=m.uv_layers.active.data
        for tri in m.loop_triangles:
            if tri.material_index!=idx:continue
            pts.append([list(o.matrix_world@m.vertices[i].co) for i in tri.vertices])
            coords.append([list(uv[i].uv) for i in tri.loops])
    assert pts,(key,[m.name for m in bpy.data.materials]);xyz=np.array(pts)
    print(key,len(pts),xyz.min(axis=(0,1)),xyz.max(axis=(0,1)))
    np.savez_compressed(folder/(key+'.npz'),xyz=xyz,uv=np.asarray(coords))
