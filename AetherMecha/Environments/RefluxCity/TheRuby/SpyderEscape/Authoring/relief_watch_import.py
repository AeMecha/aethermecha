"""Import the watch on the original male VRoid skeleton and retain its authored expressions."""
import os,unreal as u
from pathlib import Path
D=Path(__file__).resolve().parents[1]/'Source/Relief';dst='/Game/AetherMecha/Cinematics/RefluxCity/SpyderEscape/Relief';root='/Game/AetherMecha/Characters/'
E=u.EditorAssetLibrary;tools=u.AssetToolsHelpers.get_asset_tools();ml=u.MaterialEditingLibrary
def imp(name,ext,opt=None):
 task=u.AssetImportTask();task.filename=str(D/(name+ext));task.destination_name=name;task.destination_path=dst;task.automated=task.replace_existing=task.save=True
 if opt:task.options=opt
 tools.import_asset_tasks([task]);asset=u.load_asset(dst+'/'+name);assert asset,name;return asset
def mi(name,parent):
 path=dst+'/'+name
 obj=u.load_asset(path) if E.does_asset_exist(path) else tools.create_asset(name,dst,u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew())
 ml.set_material_instance_parent(obj,parent);return obj
ryder=u.load_asset(root+'Ryder/SK_Ryder');sk=ryder.skeleton
u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
op=u.FbxImportUI();op.automated_import_should_detect_type=False;op.mesh_type_to_import=u.FBXImportType.FBXIT_SKELETAL_MESH;op.import_as_skeletal=True;op.import_materials=False;op.import_textures=False;op.import_animations=False;op.create_physics_asset=False;op.skeleton=sk
sd=op.skeletal_mesh_import_data;sd.set_editor_property('import_morph_targets',True);sd.set_editor_property('normal_import_method',u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
for ix,(variant,base) in enumerate([('Iron','Ryder'),('Ash','Chuck'),('Flint','Ryder')]):
 if os.getenv('WATCH_ASH_ONLY') and variant!='Ash':continue
 if os.getenv('WATCH_HELMETS') and variant=='Ash':continue
 source=u.load_asset(root+base+'/SK_'+base);orig={str(s.material_slot_name):s.material_interface for s in source.materials}
 portrait=mi('MI_Watch_'+variant+'_Face',orig[base+'_Face']);tex=imp('T_Watch_'+variant+'_Face','.png')
 ml.set_material_instance_texture_parameter_value(portrait,'Surface',tex);E.save_loaded_asset(portrait,False)
 orig[base+'_Face']=portrait
 for name,tint in [('Shell',(.18,.20,.19)),('Lapel',(.29,.28,.265)),('Binding',(.40,.39,.36)),('BeardFiber',[(.72,.64,.54),(.86,.82,.75),(.44,.36,.29)][ix])]:
  key=base+'_'+name
  if key not in orig:continue
  m=mi('MI_Watch_'+variant+'_'+name,orig[key]);ml.set_material_instance_vector_parameter_value(m,'Tint',u.LinearColor(*tint,1));E.save_loaded_asset(m,False);orig[key]=m
 for slot,asset in [('Visor','M_Shift_ClearVisor'),('Canvas','M_Shift_Weave'),('Ceramic','M_Shift_Ceramic'),('Gasket','M_Arc_Carbon'),('Nickel','M_Arc_Alloy'),('Rescue','M_Line_WatchRed'),('Rank','M_Line_UnitStripe'),('Signal','M_Rail_ShiftIndicator')]:
  m=u.load_asset(dst+'/'+asset);ml.set_material_usage(m,u.MaterialUsage.MATUSAGE_SKELETAL_MESH);ml.set_material_usage(m,u.MaterialUsage.MATUSAGE_MORPH_TARGETS);E.save_loaded_asset(m,False);orig['W9_'+slot]=m
 if variant=='Ash':
  for slot,tint in [('Slate',(.060,.060,.064)),('Silver',(.30,.297,.281)),('Pewter',(.148,.15,.145))]:
   nm='M_WatchHair_'+slot;path=dst+'/'+nm
   mat=u.load_asset(path) if E.does_asset_exist(path) else tools.create_asset(nm,dst,u.Material,u.MaterialFactoryNew())
   ml.delete_all_material_expressions(mat);mat.set_editor_property('two_sided',True)
   col=ml.create_material_expression(mat,u.MaterialExpressionConstant3Vector);col.constant=u.LinearColor(*tint,1);ml.connect_material_property(col,'',u.MaterialProperty.MP_BASE_COLOR)
   r=ml.create_material_expression(mat,u.MaterialExpressionConstant);r.r=.55;ml.connect_material_property(r,'',u.MaterialProperty.MP_ROUGHNESS)
   ml.set_material_usage(mat,u.MaterialUsage.MATUSAGE_SKELETAL_MESH);ml.set_material_usage(mat,u.MaterialUsage.MATUSAGE_MORPH_TARGETS);ml.recompile_material(mat);E.save_loaded_asset(mat,False);orig['W9_'+slot]=mat
 for key in list(orig):
  if key.endswith(('_Shell','_TrouserWeave','_Lapel','_Shirt','_Undershirt')):orig[key]=u.load_asset(dst+'/M_Shift_Weave')
 mesh=imp('SK_Watch_'+variant,'.fbx',op);slots=list(mesh.materials)
 for sl in slots:
  key=str(sl.get_editor_property('imported_material_slot_name'));sl.material_slot_name=u.Name(key);sl.material_interface=orig[key];assert sl.material_interface,key
 mesh.set_editor_property('materials',slots);assert E.save_loaded_asset(mesh,False) and mesh.skeleton==sk
 morphs=list(map(str,mesh.get_all_morph_target_names()));assert len(morphs)>=40
 print('MALE WATCH',variant,mesh.get_bounds(),[n for n in morphs if n.endswith(('ALL_Surprised','EYE_Close','MTH_A'))])
print('EX47 SUCCESS')
