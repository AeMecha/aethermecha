"""Bind the sandal cuffs and back straps to the same anatomical surface as the ankle."""
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform

def fit_sandals(body,parts):
    mesh=body.data;mesh.calc_loop_triangles()
    world=[body.matrix_world@v.co for v in mesh.vertices]
    triangles=[tuple(t.vertices) for t in mesh.loop_triangles]
    tree=BVHTree.FromPolygons(world,triangles,all_triangles=True)
    for part in parts:
        is_cuff='ankle strap' in part.name or 'ankle buckle' in part.name
        is_stay='backstay' in part.name
        if not (is_cuff or is_stay):continue
        for v in part.data.vertices:
            p=part.matrix_world@v.co
            hit,normal,index,dist=tree.find_nearest(p)
            ids=triangles[index];axes=(Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1)))
            coeff=barycentric_transform(hit,*[world[i] for i in ids],*axes)
            wt={}
            for i,w in zip(ids,coeff):
                for g in mesh.vertices[i].groups:
                    name=body.vertex_groups[g.group].name
                    wt[name]=wt.get(name,0.)+max(0.,w)*g.weight
            total=sum(wt.values())
            if total<=0:continue
            blend=1. if is_cuff else min(1.,max(0.,(p.z-.018)/.069))
            original={part.vertex_groups[g.group].name:g.weight for g in v.groups}
            weights={n:blend*wt.get(n,0.)/total+(1-blend)*original.get(n,0.) for n in wt.keys()|original.keys()}
            for n in original:part.vertex_groups[n].remove([v.index])
            for n,w in weights.items():
                if w<.0001:continue
                group=part.vertex_groups.get(n) or part.vertex_groups.new(name=n)
                group.add([v.index],w,'REPLACE')
