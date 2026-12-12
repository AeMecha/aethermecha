"""Install the original animated hardware and seated operator in the editable Blender assembly."""
from pathlib import Path
import bpy,bmesh,math,gzip,json
from mathutils import Vector,Matrix,Euler
root=Path(__file__).resolve().parents[2]/'Source'
dest=root/'EX47E_Industrial';pilot=dest/'Pilot'
with gzip.open(dest/'Articulation.json.gz','rt') as fp:rows=json.load(fp)
with gzip.open(pilot/'HelmetSocket.json.gz','rt') as fp:helmet=json.load(fp)
scene=bpy.context.scene;scene.frame_start=648;scene.frame_end=984;scene.render.fps=24
anchor=Vector(rows['820']['Carriage'][:3]);anchor.z-=215.5
mirror=Matrix.Diagonal(Vector((1,-1,1)))
def import_fbx(path,**options):
    before=set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=str(path),**options)
    return list(set(bpy.data.objects)-before)
def copy_object(ob):
    child=ob.copy();scene.collection.objects.link(child);return child
by={n:bpy.data.objects[n] for n in rows['820'] if n in bpy.data.objects}
for base in ('Piston','PressureHose','ControlSticks','SwitchHousing','CloseSwitch'):
    keys=[n for n in rows['820'] if n.startswith({'Piston':'Ram','PressureHose':'Hose'}.get(base,base))]
    src=import_fbx(root/'Walker'/('SM_Lantern_'+base+'.fbx'))[0]
    for i,key in enumerate(keys):
        ob=src if i==0 else copy_object(src);ob.name=key;by[key]=ob
objects=import_fbx(pilot/'SeatedJay.fbx',anim_offset=648.)
arm=next(o for o in objects if o.type=='ARMATURE')
jay=bpy.data.objects.new('Pilot',None);scene.collection.objects.link(jay);arm.parent=jay
arm.hide_set(True);by['Pilot']=jay
body=next(o for o in objects if o.type=='MESH')
inside={'Hair','Lock','Knit','Scarf','Face','Liner','Brows','Mouth','Iris','Catchlight','Sclera','Lashes','EyeRim'}
bm=bmesh.new();bm.from_mesh(body.data)
hidden=[f for f in bm.faces if body.data.materials[f.material_index].name.split('_')[-1] in inside]
bmesh.ops.delete(bm,geom=hidden,context='FACES');bm.to_mesh(body.data);bm.free()
for mat in body.data.materials:
    if not mat:continue
    tag=mat.name.split('_')[-1]
    color={'Skin':(.42,.23,.14),'Shell':(.065,.041,.027),'Binding':(.095,.058,.029),'Shirt':(.053,.054,.054),'Rivets':(.242,.22,.187),'Metal':(.21,.20,.18),'Lapel':(.096,.066,.042)}.get(tag,(.039,.035,.031))
    mat.diffuse_color=(*color,1)
    if mat.use_nodes:
        shader=next((n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
        if shader:shader.inputs['Base Color'].default_value=(*color,1)
visor=bpy.data.objects['Helmet'];visor.parent=None;by['Helmet']=visor
for key,obj in by.items():
    obj.rotation_mode='QUATERNION'
    prev=None
    for frame,pose in rows.items():
        v=helmet[frame] if key=='Helmet' else pose[key]
        obj.location=mirror@((Vector(v[:3])-anchor)*.01)
        e=Euler(tuple(math.radians(a) for a in (-v[3],-v[4],v[5])),'XYZ')
        q=(mirror@e.to_matrix()@mirror).to_quaternion()
        if prev and q.dot(prev)<0:q.negate()
        obj.rotation_quaternion=q;prev=q;obj.scale=v[6:]
        for channel in ('location','rotation_quaternion','scale'):obj.keyframe_insert(data_path=channel,frame=int(frame),group=key)
for ob in [o for o in scene.objects if o.parent and o.parent.name.startswith('Foot')]:
    toe=round(ob.location.x/.182)+1
    for f,pose in rows.items():
        row=pose[ob.parent.name];roll=math.radians(-row[3])
        height=row[2]+2902-14*math.cos(roll)+min(-64*math.sin(roll),34*math.sin(roll))
        t=max(0,min(1,(height-5.)/14.));ob.rotation_euler.x=-math.radians((5.6-.9*abs(toe-1))*t*t*(3.-2*t))
        ob.keyframe_insert(data_path='rotation_euler',index=0,frame=int(f))
# The Blender material preview includes coat, gasket, view glass and the printed display fallback.
for name in ('Windshield','Sleeve','Steel','Chrome','Graphite','Rubber','Porcelain','Amber','LampGlass','Coolant','Display'):
    mat=bpy.data.materials[name];color=list(mat.diffuse_color);mat.use_nodes=True;tree=mat.node_tree
    shader=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED');shader.inputs['Base Color'].default_value=color
    shader.inputs['Roughness'].default_value=.46
    if name in ('Steel','Chrome','Graphite'):
        shader.inputs['Metallic'].default_value=.83;shader.inputs['Roughness'].default_value=.31
    if name in ('Windshield','Sleeve'):
        alpha=.15 if name=='Windshield' else .12
        shader.inputs['Alpha'].default_value=alpha;shader.inputs['Roughness'].default_value=.16
        mat.diffuse_color=(*color[:3],alpha)
    if name in ('Coolant','LampGlass','Amber'):
        shader.inputs['Emission Color'].default_value=color;shader.inputs['Emission Strength'].default_value=1.7
    if name=='Display':
        tex=tree.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(dest/'T_EX47E_Readout.png'));tex.image.pack()
        uv=tree.nodes.new('ShaderNodeTexCoord');mapping=tree.nodes.new('ShaderNodeMapping')
        mapping.inputs['Scale'].default_value=(-1,1,1);mapping.inputs['Location'].default_value=(1,0,0)
        tree.links.new(uv.outputs['UV'],mapping.inputs['Vector']);tree.links.new(mapping.outputs['Vector'],tex.inputs['Vector'])
        for socket in ('Base Color','Emission Color'):tree.links.new(tex.outputs['Color'],shader.inputs[socket])
        shader.inputs['Emission Strength'].default_value=1.3
# Retain the optical separation between both laminate faces in Blender's viewport.
inner=bpy.data.materials['GlassInner'];inner.use_nodes=True
sdr=next(n for n in inner.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
sdr.inputs['Base Color'].default_value=(.12,.095,.077,1);sdr.inputs['Roughness'].default_value=.13
sdr.inputs['Alpha'].default_value=.045;sdr.inputs['IOR'].default_value=1.5
inner.diffuse_color=(.12,.095,.077,.045)
feed=bpy.data.materials.get('Cable')
if feed:
    feed.diffuse_color=(.055,.060,.067,1);feed.use_nodes=True
    principled=next(n for n in feed.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    principled.inputs['Base Color'].default_value=feed.diffuse_color;principled.inputs['Metallic'].default_value=.30;principled.inputs['Roughness'].default_value=.50
fluid=bpy.data.materials['Coolant'];tree=fluid.node_tree;nodes=tree.nodes;links=tree.links
principled=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
uv=nodes.new('ShaderNodeTexCoord');axis=nodes.new('ShaderNodeSeparateXYZ');links.new(uv.outputs['UV'],axis.inputs[0])
phase=nodes.new('ShaderNodeMath');phase.operation='MULTIPLY_ADD'
links.new(axis.outputs['X'],phase.inputs[0]);phase.inputs[1].default_value=25.85
driver=phase.inputs[2].driver_add('default_value').driver;driver.expression='-frame * 0.41'
wave=nodes.new('ShaderNodeMath');wave.operation='SINE';links.new(phase.outputs[0],wave.inputs[0])
energy=nodes.new('ShaderNodeMath');energy.operation='MULTIPLY_ADD';energy.inputs[1].default_value=.78;energy.inputs[2].default_value=1.35
links.new(wave.outputs[0],energy.inputs[0]);links.new(energy.outputs[0],principled.inputs['Emission Strength'])

for f,label in [(696,'Operator seated'),(761,'Hatch closes'),(816,'Pressure seal'),(847,'Step off'),(954,'Searchlights sweep')]:
    scene.timeline_markers.new(label,frame=f)
scene.frame_set(820);bpy.context.view_layer.update()
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        view=area.spaces.active;view.region_3d.view_location=(0,0,1.95);view.region_3d.view_distance=7.6
        view.region_3d.view_rotation=Vector((-.39,-.91,-.10)).to_track_quat('-Z','Y')
        view.overlay.show_overlays=False;view.shading.color_type='MATERIAL';view.shading.type='MATERIAL'
assert 'HatchRodPort' in by and 'HatchCylinderStarboard' in by and len(rows)==337
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(dest/'EX47E_Industrial.blend'),compress=True)
print('ASSEMBLY',len(by),'animated parts',arm.animation_data.action.frame_range[:],len(rows))
