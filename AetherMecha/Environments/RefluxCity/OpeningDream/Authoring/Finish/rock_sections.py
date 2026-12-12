"""Keep original rock surfaces and normals, grouping them into local meshes for Lumen card capture."""
from pathlib import Path
from collections import defaultdict
from math import floor
import bpy, json
root=Path(__file__).resolve().parents[2]/'Source'
out=root/'Finish/Rock';out.mkdir(exist_ok=True)
record=[]
for name in ['HangingCathedrals','VaultFringe','StoneButtresses','EnclosingKarst']:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(root/('SM_'+name+'.fbx')))
    obj=next(o for o in bpy.context.selected_objects if o.type=='MESH')
    mesh=obj.data
    points=[obj.matrix_world @ v.co for v in mesh.vertices]
    normalmat=obj.matrix_world.to_3x3().inverted().transposed()
    normals=[(normalmat@v.normal).normalized() for v in mesh.vertices]
    groups=defaultdict(list)
    if name=='EnclosingKarst':
        for face in mesh.polygons:
            pt=obj.matrix_world @ face.center
            groups[(floor((pt.x+50)/130),floor((pt.y+50)/130),floor((pt.z+70)/110))].append(tuple(face.vertices))
    else:
        parent=list(range(len(points)))
        def rootid(i):
            while parent[i]!=i:
                parent[i]=parent[parent[i]];i=parent[i]
            return i
        for edge in mesh.edges:
            i,j=edge.vertices
            parent[rootid(i)]=rootid(j)
        # Group closed columns close to one another. Each column keeps its continuous silhouette.
        for face in mesh.polygons:
            vid=tuple(face.vertices);pt=points[rootid(vid[0])]
            cell=39 if name=='HangingCathedrals' else 76
            groups[(floor(pt.x/cell),floor(pt.y/cell),0)].append(vid)
    count=0
    for idx,faces in enumerate(groups.values()):
        ids=sorted({i for f in faces for i in f})
        mapping={i:j for j,i in enumerate(ids)}
        center=[.5*(max(points[i][d] for i in ids)+min(points[i][d] for i in ids)) for d in range(3)]
        nm='SM_'+name+'_'+str(idx).zfill(2)
        model=bpy.data.meshes.new(nm)
        model.from_pydata([tuple(points[i][d]-center[d] for d in range(3)) for i in ids],[],[tuple(mapping[i] for i in f) for f in faces])
        model.update();model.materials.append(mesh.materials[0])
        for f in model.polygons:f.use_smooth=True
        model.normals_split_custom_set_from_vertices([normals[i] for i in ids])
        ob=bpy.data.objects.new(nm,model);bpy.context.collection.objects.link(ob)
        bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
        bpy.ops.export_scene.fbx(filepath=str(out/(nm+'.fbx')),use_selection=True,object_types={'MESH'},axis_forward='-Y',axis_up='Z',bake_anim=False,mesh_smooth_type='FACE')
        bpy.data.objects.remove(ob,do_unlink=True);bpy.data.meshes.remove(model)
        record.append(dict(source='SM_'+name,section=nm,center=[100*center[0],-100*center[1],100*center[2]],triangles=sum(len(f)-2 for f in faces)))
        count+=len(faces)
    assert count==len(mesh.polygons)
(out/'sections.json').write_text(json.dumps(record))
print('ROCK_SECTIONS',len(record))
