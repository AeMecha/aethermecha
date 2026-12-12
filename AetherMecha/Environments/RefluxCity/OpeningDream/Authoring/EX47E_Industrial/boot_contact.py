"""Inspect animated boot triangles against the cabin and resolve heel/forefoot support from actual mesh hits."""
import bpy,json,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
scene=bpy.context.scene
cab=bpy.data.objects['Carriage'];apron=bpy.data.objects['ShinGuard']
arm=next(o for o in scene.objects if o.type=='ARMATURE')
body=next(o for o in arm.children if o.type=='MESH')
scene.frame_set(735)
def fixed_tree(o):
    mesh=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    return BVHTree.FromPolygons([v.co for v in mesh.vertices],[p.vertices[:] for p in mesh.polygons])
fixed={o:fixed_tree(o) for o in (cab,apron)}
def posed():
    m=body.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    a=np.empty((len(m.vertices),3),np.float32);m.vertices.foreach_get('co',a.ravel())
    xf=np.asarray(cab.matrix_world.inverted()@body.matrix_world);return a@xf[:3,:3].T+xf[:3,3]
base=posed();part=[];probes=[]
for sign in (-1,1):
    bootfaces=[];sole=set()
    for p in body.data.polygons:
        use=p.vertices[:];points=base[list(use)]
        if np.max(points[:,2])>.31 or np.min(sign*points[:,0])<=0:continue
        tag=body.data.materials[p.material_index].name.split('_')[-1]
        if tag in ('Sole','BootHide') or np.max(points[:,2])<.245:
            bootfaces.append(use)
        if tag=='Sole':sole.update(use)
    ids=sorted({i for p in bootfaces for i in p});lookup={j:i for i,j in enumerate(ids)}
    part.append((ids,[[lookup[j] for j in p] for p in bootfaces]))
    points=base[sorted(sole)];low=sorted(i for i in sole if base[i,2]<min(points[:,2])+.009)
    rear,front=points[:,1].min(),points[:,1].max();heel=rear+(front-rear)*.25;toe=rear+(front-rear)*.67
    groups=[[i for i in low if base[i,1]<heel],[i for i in low if base[i,1]>=toe]]
    assert all(groups),[len(x) for x in groups]
    probes.append(groups)
contacts=[];clear={};limits={}
# The measured pressure patches are attached to the poses; the cabin/apron have independent scene transforms.
for frame in range(648,985):
    scene.frame_set(frame);xyz=posed()
    for si,(ids,faces) in enumerate(part):
        side=('Port','Starboard')[si]
        for o,tree in fixed.items():
            t=o.matrix_world.inverted()@cab.matrix_world
            bp=[t@Vector(xyz[i]) for i in ids]
            if BVHTree.FromPolygons(bp,faces).overlap(tree):contacts.append((frame,side,o.name))
        for zone,indices in zip(('heel','forefoot'),probes[si]):
            gaps=[]
            for i in indices:
                p=Vector(xyz[i])
                hit=fixed[cab].ray_cast(Vector((p.x,p.y,.19)),Vector((0,0,-1)),.3)
                if hit[0] is None:continue
                gaps.append((p.z-hit[0].z)*1000)
            assert gaps,(frame,side,zone)
            clear.setdefault(side+' '+zone,[]).append(min(gaps))
for name,values in clear.items():limits[name]=[round(min(values),4),round(max(values),4)]
result={'poses':337,'sole_to_tread_mm':limits,'boot_hull_collision_frames':len(set(x[0] for x in contacts)),'example_hits':contacts[:4]}
print('BOOT CONTACT',json.dumps(result),flush=True)
out=Path(__file__).resolve().parents[2]/'Source/EX47E_Industrial/Pilot/BootContact.json'
out.write_text(json.dumps(result,indent=2)+'\n')
assert not contacts and all(-.001<=a and b<1. for a,b in limits.values()),result
