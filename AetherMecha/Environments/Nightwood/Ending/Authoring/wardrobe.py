"""Import the ending wardrobe on the approved skeleton and shade the materials for the shore."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build_assets import *
def apply():
 meshpath='/Game/AetherMecha/Cinematics/RefluxCity/SensualPrime/HandoffCast/SK_Lhaeira_Dance'
 src=load(meshpath);old={str(s.material_slot_name):s.material_interface for s in src.materials}
 settings=u.FbxImportUI()
 for k,v in dict(automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_SKELETAL_MESH,import_as_skeletal=True,import_mesh=True,import_animations=False,import_materials=False,import_textures=False,create_physics_asset=False,skeleton=src.skeleton).items():settings.set_editor_property(k,v)
 data=settings.skeletal_mesh_import_data;data.set_editor_property('import_morph_targets',True);data.set_editor_property('normal_import_method',u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
 for key in ('morph_threshold_position','threshold_position'):data.set_editor_property(key,.00001)
 t=u.AssetImportTask();t.filename=str(ROOT/'Source/SK_Lhaeira_MoonTide.fbx');t.destination_path=B+'/Performance';t.destination_name='SK_Lhaeira_MoonTide';t.automated=True;t.replace_existing=True;t.save=True;t.options=settings
 u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0');AT.import_asset_tasks([t]);mesh=load(B+'/Performance/SK_Lhaeira_MoonTide')
 assert mesh.skeleton==src.skeleton and set(mesh.get_all_morph_target_names())==set(src.get_all_morph_target_names())
 # Use the same physical strand/roughness distributions and UV backing mask. Recolour only the pigments.
 template='/Game/AetherMecha/Environments/RefluxCity/OpeningDream/ForestSilk/'
 for source,target in [('M_Lhaeira_Silk','M_VioletSilk'),('M_Lhaeira_RootBacking','M_VioletUndercoat')]:
  dest=B+'/Scenery/'+target;m=load(dest) if E.does_asset_exist(dest) else E.duplicate_asset(template+source,dest)
  base=ML.get_material_property_input_node(m,u.MaterialProperty.MP_BASE_COLOR)
  if source.endswith('Silk'):
   base.set_editor_property('code','return lerp(float3(.0028,.0023,.0047),float3(.024,.012,.040),smoothstep(.06,.98,S)) * lerp(.72,1.20,U);')
  else:base.set_editor_property('constant',u.LinearColor(.0047,.0032,.0078,1))
  done(m)
 slots=list(mesh.materials)
 for slot in slots:
  n=str(slot.material_slot_name);assert n in old,n;slot.material_interface=old[n]
 mesh.materials=slots;save(mesh)
 print('LITTORAL_WARDROBE_READY',len(mesh.get_all_morph_target_names()),len(slots))
if __name__=='__main__':apply()
