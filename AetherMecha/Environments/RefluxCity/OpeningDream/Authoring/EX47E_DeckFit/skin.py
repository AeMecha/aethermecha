"""Restore the base model's rigged skin and UVs up to the sleeve openings."""
import addon_utils
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform
before=set(bpy.data.objects)
addon_utils.enable('bl_ext.user_default.vrm',default_set=True)
assert bpy.ops.import_scene.vrm(filepath=str(src/'Base/HairSample_Male.vrm'))=={'FINISHED'}
imported=set(bpy.data.objects)-before
donor=next(ob for ob in imported if ob.type=='MESH' and ob.name.startswith('Body'))
body=bpy.data.objects['Body'];skin_mat=body.data.materials[0]
new_data=donor.data.copy();new_data.transform(body.matrix_world.inverted()@donor.matrix_world)
body.vertex_groups.clear()
for vg in donor.vertex_groups:body.vertex_groups.new(name=vg.name)
body.data=new_data
bm=bmesh.new();bm.from_mesh(new_data)
def required(face):
    x,y,z=body.matrix_world@face.calc_center_median()
    return face.material_index==0 and ((abs(x)>.238 and 1.26<z<1.49) or (abs(x)<.184 and 1.40<z<1.577))
bmesh.ops.delete(bm,geom=[f for f in bm.faces if not required(f)],context='FACES')
bm.to_mesh(new_data);bm.free()
new_data.materials.clear();new_data.materials.append(skin_mat)
for p in new_data.polygons:p.material_index=0
for o in imported:bpy.data.objects.remove(o,do_unlink=True)
bpy.context.view_layer.update()
assert next(m.object for m in body.modifiers if m.type=='ARMATURE')==arm
new_data.calc_loop_triangles()
skin_vertices=[body.matrix_world@v.co for v in new_data.vertices]
skin_tris=[t.vertices[:] for t in new_data.loop_triangles]
skin_surface=BVHTree.FromPolygons(skin_vertices,skin_tris,all_triangles=True)
def skin_weights(p):
    hit,_,i,_=skin_surface.find_nearest(p)
    ids=skin_tris[i]
    bary=barycentric_transform(hit,*(skin_vertices[j] for j in ids),V((1,0,0)),V((0,1,0)),V((0,0,1)))
    weights={}
    for v,k in zip(ids,bary):
        for entry in new_data.vertices[v].groups:
            bone=body.vertex_groups[entry.group].name
            if bone in arm.data.bones:weights[bone]=weights.get(bone,0.)+max(0.,k)*entry.weight
    total=sum(weights.values())
    assert total>.98
    return {key:q/total for key,q in weights.items() if q>1.e-5}
def skin_at(origin,direction):
    hit=skin_surface.ray_cast(V(origin),V(direction),.24)[0]
    assert hit is not None,(origin,direction)
    return hit
