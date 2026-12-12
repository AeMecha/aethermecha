from pathlib import Path
import unreal as u
here=Path(__file__).resolve().parent
exec((here/'relief_overrun_import.py').read_text().split("tex=imp(")[0])
for n,c,em,r,m in [('Ochre',(.76,.29,.035),(.18,.057,.005),.56,.38),('Bone',(.66,.58,.43),(.17,.14,.09),.59,.23),('Silver',(.73,.81,.8),(.74,.68,.55),.23,.48),('Recess',(.007,.009,.015),(.004,.003,.002),.83,.13)]:
 mat=make('Canopy'+n);mat.set_editor_property('two_sided',True);out(color(c),'BASE_COLOR');out(color(em),'EMISSIVE_COLOR');out(scalar(r),'ROUGHNESS');out(scalar(m),'METALLIC');save(mat)
u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
op=u.FbxImportUI();op.automated_import_should_detect_type=False;op.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH;op.import_as_skeletal=False;op.import_materials=False;op.import_textures=False;op.static_mesh_import_data.combine_meshes=True;op.static_mesh_import_data.auto_generate_collision=False
for name in ['ShiftStripe']+['Fracture'+str(j) for j in range(4)]:
 obj=imp('SM_UnitTwo_'+name,'.fbx',op)
 for i,sl in enumerate(obj.static_materials):
  m=asset('M_Rail_Canopy'+str(sl.material_slot_name));assert m,str(sl.material_slot_name);obj.set_material(i,m)
 assert E.save_loaded_asset(obj,False)
code=(here/'relief_stalker_import.py').read_text().replace("'GC_Breach_'","'GC_UnitTwo_Rake'").replace('frame_end=201','frame_end=176').replace("print('EX47 SUCCESS')","")
exec(code)
print('EX47 SUCCESS')
