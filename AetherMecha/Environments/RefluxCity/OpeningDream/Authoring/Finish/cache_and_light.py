from pathlib import Path
import json,sys,unreal as u
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent))
from departure_stage import B,E,A,levels,V
assert levels.load_level(B+'/L_OpeningDream')
actors={a.get_actor_label():a for a in A.get_all_level_actors()}
src={'SM_EnclosingKarst':'Enclosing karst | floor, walls and ceiling','SM_HangingCathedrals':'Great fluted stalactites','SM_VaultFringe':'Dripstone curtains','SM_StoneButtresses':'Natural limestone buttresses'}
rock=here.parents[1]/'Source/Finish/Rock'
data=json.loads((rock/'sections.json').read_text())
dst=B+'/Finish/Rock'
tools=u.AssetToolsHelpers.get_asset_tools()
u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
ui=u.FbxImportUI();ui.automated_import_should_detect_type=False;ui.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH;ui.import_mesh=True;ui.import_materials=False;ui.import_textures=False
ui.static_mesh_import_data.set_editor_property('normal_import_method',u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS);ui.static_mesh_import_data.generate_lightmap_u_vs=False;ui.static_mesh_import_data.auto_generate_collision=False
tasks=[]
for row in data:
    name=row['section']
    if E.does_asset_exist(dst+'/'+name):continue
    t=u.AssetImportTask();t.filename=str(rock/(name+'.fbx'));t.destination_path=dst;t.destination_name=name;t.automated=True;t.options=ui;t.save=True;tasks.append(t)
for n in range(0,len(tasks),24):tools.import_asset_tasks(tasks[n:n+24])
bounds={k:[] for k in src}
for row in data:
    original=actors[src[row['source']]];c=original.static_mesh_component
    n=row['section'];m=u.load_asset(dst+'/'+n);assert m,n
    mat=c.get_material(0);slots=m.static_materials
    if slots[0].material_interface!=mat:
        slots[0].material_interface=mat;m.static_materials=slots;assert E.save_loaded_asset(m,False)
    label='Cache section | '+n.removeprefix('SM_')
    location=original.get_actor_transform().transform_location(V(*row['center']))
    a=actors.get(label) or A.spawn_actor_from_class(u.StaticMeshActor,location)
    a.set_actor_label(label);a.set_folder_path('Foundations / Local rock sections');a.tags=['OpeningDream'];s=a.static_mesh_component
    s.set_static_mesh(m);s.set_editor_property('lighting_channels',c.get_editor_property('lighting_channels'))
    a.set_actor_location_and_rotation(location,original.get_actor_rotation(),False,False)
    a.set_actor_scale3d(original.get_actor_scale3d());s.set_cast_shadow(c.cast_shadow);a.set_actor_enable_collision(False)
    center,extent=a.get_actor_bounds(False)
    bounds[row['source']].append((center-extent,center+extent))
for name,label in src.items():
    a=actors[label];c=a.static_mesh_component
    center,extent=a.get_actor_bounds(False)
    for d in ['x','y','z']:
        oldlo,oldhi=getattr(center-extent,d),getattr(center+extent,d)
        newlo=min(getattr(v[0],d) for v in bounds[name]);newhi=max(getattr(v[1],d) for v in bounds[name])
        assert max(abs(oldlo-newlo),abs(oldhi-newhi))<6.,(name,d,oldlo,newlo,oldhi,newhi)
    c.set_visibility(False);a.set_actor_hidden_in_game(True)
lamp=actors['Lantern | blue gallery reflection'];lamp.light_component.set_intensity(6.)
for seqname in ['LS_OpeningDream','LS_OpeningDream_Clean']:
    seq=u.load_asset(B+'/Edit/'+seqname)
    b=next(b for b in seq.get_bindings() if str(b.get_display_name())=='Lantern | amber instrument return')
    ch=b.get_child_possessables()[0].get_tracks()[0].get_sections()[0].get_all_channels()[0]
    for k in ch.get_keys():k.set_value({0:2.8,780:2.8,797:8.5,819:7.,1992:7.}[k.get_time().frame_number.value])
    assert E.save_loaded_asset(seq,False)
pp=actors['Cavern exposure and optical title'].settings
pp.set_editor_property('lumen_scene_view_distance',54000.)
pp.set_editor_property('override_lumen_scene_detail',True);pp.set_editor_property('lumen_scene_detail',2.)
actors['Cavern exposure and optical title'].settings=pp
assert levels.save_current_level()
print('CACHE_SECTIONS_SAVED',len(data))
