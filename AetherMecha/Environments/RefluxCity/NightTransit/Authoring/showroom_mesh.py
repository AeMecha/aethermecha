"""Bake the posed EX-47E Night Cab assembly for the single dealer projection."""
import bpy
from pathlib import Path
from mathutils import Matrix, Vector
base=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(base.parent/'OpeningDream/Source/EX47E_NightCab/EX47E_NightCab.blend'))
deps=bpy.context.evaluated_depsgraph_get()
pieces=[];classes={}
ducts={side:bpy.data.objects['Exhaust duct '+side] for side in ('Port','Starboard')}
# Scale the shell and blades about the same inboard mounting face.
duct_transform={}
for side,duct in ducts.items():
    blade=bpy.data.objects['Impeller '+side]
    inward=(blade.matrix_world.translation-duct.matrix_world.translation).normalized()
    corners=[duct.matrix_world@Vector(v) for v in duct.bound_box]
    pivot=duct.matrix_world.translation
    mount=pivot+inward*max((c-pivot).dot(inward) for c in corners)
    fit=Matrix.Translation(mount)@Matrix.Scale(.82,4)@Matrix.Translation(-mount)
    duct_transform[duct.name]=duct_transform[blade.name]=fit
for o in list(bpy.context.scene.objects):
    if o.type!='MESH' or o.hide_render:continue
    # The source film refracts the scene through these volumes. Baking them as
    # hull polygons gives the projection two solid cones behind the impellers.
    if any(slot.material and slot.material.name=='ExhaustMist' for slot in o.material_slots):continue
    ev=o.evaluated_get(deps);mesh=bpy.data.meshes.new_from_object(ev,depsgraph=deps)
    mesh.transform(duct_transform.get(o.name,Matrix.Identity(4))@ev.matrix_world)
    for i,m in enumerate(list(mesh.materials)):
        s=m.name.lower() if m else ''
        mat=('Arc' if any(k in s for k in ('led','lamp','amber','emit','fluid','guide','phosphor','pilotgreen')) else 'Pane' if any(k in s for k in ('glass','visor','glaz','canopy')) else 'Frame' if any(k in s for k in ('iron','graphite','seal','fabric','black','rubber','carbon','liner')) else 'Hull')
        if mat not in classes:classes[mat]=bpy.data.materials.new('AD_'+mat)
        mesh.materials[i]=classes[mat]
    obj=bpy.data.objects.new('Print',mesh);pieces.append(obj)
for obj in pieces:bpy.context.collection.objects.link(obj)
bpy.ops.object.select_all(action='DESELECT')
for obj in pieces:obj.select_set(True)
bpy.context.view_layer.objects.active=pieces[0];bpy.ops.object.join();obj=bpy.context.object;obj.name='SM_EX47E_DealerPrint'
coords=[v.co for v in obj.data.vertices];print('SHOWROOM',len(coords),len(obj.data.polygons),[tuple(round(f(s[i] for s in coords),2) for i in range(3)) for f in (min,max)])
bpy.ops.export_scene.fbx(filepath=str(base/'Source/SM_EX47E_DealerPrint.fbx'),use_selection=True,object_types={'MESH'},bake_anim=False,axis_forward='-Y',axis_up='Z',mesh_smooth_type='FACE')

