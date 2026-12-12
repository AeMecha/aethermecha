from pathlib import Path
import unreal as u

S=Path(__file__).resolve().parents[1]/'Source';B='/Game/AetherMecha/Environments/RefluxCity/OpeningDream'
E=u.EditorAssetLibrary;tools=u.AssetToolsHelpers.get_asset_tools()
u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
fleet='SM_Fleet_Local'
old_train=E.load_asset(B+'/District/'+fleet)
train_slots={str(slot.get_editor_property('imported_material_slot_name')):slot.material_interface for slot in old_train.static_materials}
parts=['HeelStop','TractionTread','LanternTenements','LiftCloister','KilnArchive']
for name in [fleet,*('SM_KG_'+part for part in parts)]:
    task=u.AssetImportTask();task.filename=str(S/(name+'.fbx'));task.destination_path=B+'/District';task.destination_name=name;task.automated=True;task.save=True;task.replace_existing=True;task.replace_existing_settings=True
    ui=u.FbxImportUI()
    for k,v in dict(automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH,import_mesh=True,import_as_skeletal=False,import_materials=False,import_textures=False).items():ui.set_editor_property(k,v)
    data=ui.static_mesh_import_data;data.set_editor_property('generate_lightmap_u_vs',False);data.set_editor_property('auto_generate_collision',False);data.set_editor_property('normal_import_method',u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
    task.options=ui;tools.import_asset_tasks([task]);mesh=E.load_asset(B+'/District/'+name);slots=mesh.static_materials
    for i,slot in enumerate(slots):
        n=str(slot.get_editor_property('imported_material_slot_name'))
        mat=train_slots[n] if name==fleet else E.load_asset(B+'/Materials/MI_'+n) if n in ('RoomGlass','SleepGlass','ShopGlass') else E.load_asset(B+'/Materials/M_'+n) or E.load_asset('/Game/AetherMecha/Environments/RefluxCity/DreamsTunnel/Materials/M_DT_'+n)
        assert mat,(name,n);slot.material_interface=mat;slots[i]=slot
    mesh.static_materials=slots;assert E.save_loaded_asset(mesh,False)
    print('DEPARTURE_MESH',name)


from station_optical_material import build
for name in ('M_TerraceAir','M_HeadlampAir','M_KilnPlatformDrift'):build(name)
import json,gzip
# The other three cabs retain their travelling loop.
path=B+'/Performance/A_KilnTraction';clip=E.load_asset(path) if E.does_asset_exist(path) else E.duplicate_asset(B+'/Performance/A_PlatformWait_Operator',path)
with gzip.open(S/'KG_TractionLeg.json.gz','rt') as f:tracks=json.load(f)
c=clip.controller;c.open_bracket('Left boot rides the hinged tread',False)
for n,rows in tracks.items():
 assert c.set_bone_track_keys(n,[u.Vector(*r[:3]) for r in rows],[u.Quat(*r[3:]) for r in rows],[u.Vector(1,1,1)]*len(rows),False)
c.close_bracket(False);assert E.save_loaded_asset(clip,False)
task=u.AssetImportTask();task.filename=str(S/'SW_BG_Alarm.wav');task.destination_path=B+'/Audio';task.automated=True;task.save=True;task.replace_existing=True;tools.import_asset_tasks([task]);assert task.imported_object_paths
# Tint the existing highlight card. Its shape, occlusion and UVs still belong to her eyes.
lib=u.MaterialEditingLibrary
src=E.load_asset('/Game/AetherMecha/Characters/Lhaeira/Materials/MI_LH_EyeLight')
folder=B+'/Materials/';path=folder+'M_DreamEyeLight';mi=folder+'MI_DreamEyeLight'
m=E.load_asset(path) if E.does_asset_exist(path) else E.duplicate_asset(src.parent.get_path_name().split('.')[0],path)
prop=u.MaterialProperty.MP_BASE_COLOR
base=lib.get_material_property_input_node(m,prop)
if not isinstance(base,u.MaterialExpressionCustom):
 expr=lib.create_material_expression(m,u.MaterialExpressionCustom);expr.set_editor_property('output_type',u.CustomMaterialOutputType.CMOT_FLOAT3)
 pins=[]
 for key in ('Base','T'):
  pin=u.CustomInput();pin.set_editor_property('input_name',key);pins.append(pin)
 expr.set_editor_property('inputs',pins)
 time=lib.create_material_expression(m,u.MaterialExpressionCollectionParameter);time.set_editor_property('collection',E.load_asset(folder+'MPC_Opening'));time.set_editor_property('parameter_name','Seconds')
 assert lib.connect_material_expressions(base,'',expr,'Base') and lib.connect_material_expressions(time,'',expr,'T')
 assert lib.connect_material_property(expr,'',prop)
else:expr=base
expr.set_editor_property('code','float w=smoothstep(79.72,80.76,T);return Base*lerp(float3(1,1,1),float3(1.,.15,.12),w);')
lib.recompile_material(m);assert E.save_loaded_asset(m,False)
instance=E.load_asset(mi) if E.does_asset_exist(mi) else E.duplicate_asset(src.get_path_name().split('.')[0],mi)
lib.set_material_instance_parent(instance,m);lib.update_material_instance(instance);assert E.save_loaded_asset(instance,False)
# The small specular card is brighter than the red iris on the last few frames.
emissive=u.MaterialProperty.MP_EMISSIVE_COLOR
output=lib.get_material_property_input_node(m,emissive)
if not (output and str(output.get_editor_property('desc'))=='Warm corneal reflection'):
 inputs=lib.get_inputs_for_material_expression(m,expr)
 tnode=next(v for v in inputs if isinstance(v,u.MaterialExpressionCollectionParameter))
 glint=lib.create_material_expression(m,u.MaterialExpressionCustom)
 glint.set_editor_property('output_type',u.CustomMaterialOutputType.CMOT_FLOAT3)
 pins=[]
 for name in ['T','Color']:
  pin=u.CustomInput();pin.set_editor_property('input_name',name);pins.append(pin)
 glint.set_editor_property('inputs',pins);glint.set_editor_property('code','return float3(1.20,.106,.052)*smoothstep(79.82,80.84,T)*saturate(Color.r);')
 assert lib.connect_material_expressions(tnode,'',glint,'T') and lib.connect_material_expressions(expr,'',glint,'Color')
 final=glint
 if output:
  final=lib.create_material_expression(m,u.MaterialExpressionAdd);assert lib.connect_material_expressions(output,'',final,'A') and lib.connect_material_expressions(glint,'',final,'B')
 final.set_editor_property('desc','Warm corneal reflection');assert lib.connect_material_property(final,'',emissive);lib.recompile_material(m);assert E.save_loaded_asset(m,False)
