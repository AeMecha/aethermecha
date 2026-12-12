"""Import the watch wardrobe and its close-up normal/finish maps on the existing cast."""
from pathlib import Path
import unreal as u
a=Path(__file__).resolve().parent
exec((a/'relief_overrun_import.py').read_text().split('tex=imp(')[0])
mat=make('ShiftIndicator');out(color((.028,.12,.105)),'BASE_COLOR');out(color((.13,1.19,.79)),'EMISSIVE_COLOR');out(scalar(.27),'ROUGHNESS');M.set_material_usage(mat,u.MaterialUsage.MATUSAGE_SKELETAL_MESH);save(mat)
for name,col in [('Ceramic',(.066,.086,.110)),('Weave',(.039,.052,.063))]:
 normal=imp('T_WatchHD_'+name+'N','.png');normal.set_editor_property('srgb',False);normal.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_NORMALMAP);E.save_loaded_asset(normal,False)
 finish=imp('T_WatchHD_'+name+'Finish','.png');finish.set_editor_property('srgb',False);finish.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_MASKS);E.save_loaded_asset(finish,False)
 mat=asset('M_Shift_'+name);M.delete_all_material_expressions(mat)
 uv=node(u.MaterialExpressionTextureCoordinate,u_tiling=2.4 if name=='Weave' else 1.27,v_tiling=2.4 if name=='Weave' else 1.27)
 t=node(u.MaterialExpressionTextureSample,texture=finish,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)
 n=node(u.MaterialExpressionTextureSample,texture=normal,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_NORMAL)
 for sampler in (t,n):M.connect_material_expressions(uv,'',sampler,'Coordinates')
 out(n,'NORMAL');out(custom('return C*(.54+F.r)+float3(.29,.32,.34)*F.g;',{'C':color(col),'F':t}),'BASE_COLOR')
 out(custom('return saturate(F.b);',{'F':t},1),'ROUGHNESS');out(scalar(.47 if name=='Ceramic' else .045),'METALLIC')
 mat.set_editor_property('two_sided',True);M.set_material_usage(mat,u.MaterialUsage.MATUSAGE_SKELETAL_MESH);M.set_material_usage(mat,u.MaterialUsage.MATUSAGE_MORPH_TARGETS);save(mat)
exec(compile((a/'relief_watch_import.py').read_text(),str(a/'relief_watch_import.py'),'exec'),{'__file__':str(a/'relief_watch_import.py'),'__name__':'__main__'})
print('EX47 SUCCESS')
