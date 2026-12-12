"""Export the face triangles in their original bind pose, in metres, with portrait UVs."""
import bpy,sys,numpy as np
name,destination=sys.argv[sys.argv.index('--')+1:]
obj=next(o for o in bpy.context.scene.objects if o.type=='MESH' and any(m and m.name==name for m in o.data.materials))
mesh=obj.data;mesh.calc_loop_triangles()
slot=mesh.materials.find(name);uv=mesh.uv_layers.active.data
xyz=[];tex=[]
for tri in mesh.loop_triangles:
    if tri.material_index!=slot:continue
    xyz.append([list(obj.matrix_world@mesh.vertices[i].co) for i in tri.vertices])
    tex.append([list(uv[i].uv) for i in tri.loops])
np.savez_compressed(destination,xyz=xyz,uv=tex)
