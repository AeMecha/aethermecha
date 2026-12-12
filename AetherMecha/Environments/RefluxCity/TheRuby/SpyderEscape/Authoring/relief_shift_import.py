"""The shift's ceramic armor, clear visors and the battered lunch carrier."""
import sys,os
from pathlib import Path
a=Path(__file__).resolve().parent;sys.path.insert(0,str(a))
import unreal as u
exec((a/'relief_overrun_import.py').read_text().split("tex=imp(")[0])
def finish(n):
 path=dst+'/'+n
 m=asset(n) if E.does_asset_exist(path) else T.create_asset(n,dst,u.Material,u.MaterialFactoryNew());M.delete_all_material_expressions(m)
 m.set_editor_property('two_sided',True);return m
for n,base,steel,rough in [('Weave',(.048,.052,.044),.03,.77),('Ceramic',(.079,.086,.079),.42,.39),('TinOchre',(.34,.120,.021),.46,.42)]:
 mat=finish('M_Shift_'+n)
 tex=node(u.MaterialExpressionTextureSample,texture=asset('T_Arc_MillFinish'),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
 out(custom('return C*(.60+.68*T.r)+float3(.075,.073,.067)*T.b;',{'C':color(base),'T':tex}),'BASE_COLOR')
 out(scalar(steel),'METALLIC');out(custom('return saturate('+str(rough)+'+.21*(T.g-.5));',{'T':tex},1),'ROUGHNESS')
 if n!='TinOchre':
  M.set_material_usage(mat,u.MaterialUsage.MATUSAGE_SKELETAL_MESH);M.set_material_usage(mat,u.MaterialUsage.MATUSAGE_MORPH_TARGETS)
 save(mat)
mat=finish('M_Shift_ClearVisor');mat.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
mat.set_editor_property('translucency_lighting_mode',u.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
fr=node(u.MaterialExpressionFresnel,exponent=3.5,base_reflect_fraction=.024)
out(color((.23,.18,.082)),'BASE_COLOR');out(scalar(.14),'ROUGHNESS');out(scalar(.32),'SPECULAR')
out(custom('return .125+.32*F;',{'F':fr},1),'OPACITY')
M.set_material_usage(mat,u.MaterialUsage.MATUSAGE_SKELETAL_MESH);M.set_material_usage(mat,u.MaterialUsage.MATUSAGE_MORPH_TARGETS);save(mat)
u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
op=u.FbxImportUI();op.automated_import_should_detect_type=False;op.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH;op.import_as_skeletal=False;op.import_materials=False;op.import_textures=False;op.static_mesh_import_data.combine_meshes=True;op.static_mesh_import_data.auto_generate_collision=False;op.static_mesh_import_data.normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS
tin=imp('SM_Shift_LunchTin','.fbx',op)
for i,sl in enumerate(tin.static_materials):
 name=str(sl.material_slot_name);tin.set_material(i,asset({'Enamel':'M_Shift_TinOchre','Graphite':'M_Arc_Carbon','Alloy':'M_Arc_Alloy','Label':'M_Line_UnitStripe'}[name]))
E.save_loaded_asset(tin,False)
for script in ('relief_watch_import.py','relief_effects_import.py'):
 exec(compile((a/script).read_text(),str(a/script),'exec'),{'__file__':str(a/script),'__name__':'__main__'})
print('EX47 SUCCESS')

