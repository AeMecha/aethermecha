from pathlib import Path
import json,unreal as u
for name in ('Tomas','Harlan','Ivo','Commuter'):
    p='/Game/AetherMecha/Characters/TheRuby/AnimeCast/'+('VRoid/Sample4/SK_Sample4' if name=='Commuter' else 'Miners/SK_Ruby_Miner_'+name)
    m=u.load_asset(p);g=u.DynamicMesh()
    u.GeometryScript_AssetUtils.copy_mesh_from_skeletal_mesh(m,g,u.GeometryScriptCopyMeshFromAssetOptions(),u.GeometryScriptMeshReadLOD())
    Q=u.GeometryScript_MeshQueries
    verts=[Q.get_vertex_position(g,i)[0].to_tuple() for i in range(Q.get_vertex_count(g))]
    faces=[];uv=[];materials=[]
    for i in range(g.get_triangle_count()):
        inds,_=Q.get_triangle_indices(g,i);indexes=[inds.x,inds.y,inds.z]
        if max(verts[j][2] for j in indexes)<132:continue
        a,b,c,ok=Q.get_triangle_u_vs(g,0,i)
        faces.append(indexes);uv.append([q.to_tuple() for q in (a,b,c)]);materials.append(u.GeometryScript_Materials.get_triangle_material_id(g,i)[0])
    (Path(__file__).resolve().parents[2]/'Source/AzureGate'/(name+'_locks.json')).write_text(json.dumps(dict(v=verts,faces=faces,uv=uv,m=materials,slots=[str(x.material_slot_name) for x in m.materials]),separators=(',',':')))
print('EX47 SUCCESS')
