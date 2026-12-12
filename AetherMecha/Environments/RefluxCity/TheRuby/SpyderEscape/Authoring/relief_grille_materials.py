"""Retain the character's texture and physical highlights under the service window's deep shadow."""
from pathlib import Path
import unreal as u
here=Path(__file__).resolve().parent
exec((here/'relief_overrun_import.py').read_text().split('tex=imp(')[0])
opt=u.AbcImportSettings();opt.import_type=u.AlembicImportType.GEOMETRY_CACHE
cv=opt.conversion_settings;cv.preset=u.AbcConversionPreset.CUSTOM;cv.scale=u.Vector(1,1,1);cv.rotation=u.Vector();opt.conversion_settings=cv
sm=opt.sampling_settings;sm.frame_start=0;sm.frame_end=96;sm.skip_empty=False;opt.sampling_settings=sm
gs=opt.geometry_cache_settings;gs.flatten_tracks=True;gs.compressed_position_precision=.007;gs.motion_vectors=u.AbcGeometryCacheMotionVectorsImport.CALCULATE_MOTION_VECTORS_DURING_IMPORT;opt.geometry_cache_settings=gs
gc=imp('GC_Revenant_GrilleSaliva','.abc',opt,u.AlembicImportFactory())
mat=make('WindowSaliva');mat.set_editor_property('two_sided',True)
# A near-clear strand catches the cold slit in the door. Only the narrow reflection is hot.
mat.set_editor_property('blend_mode',u.BlendMode.BLEND_OPAQUE)
out(scalar(.43),'METALLIC')
normal=node(u.MaterialExpressionPixelNormalWS);view=node(u.MaterialExpressionCameraVectorWS)
args={'N':normal,'V':view}
out(custom('float3 n=normalize(N),v=normalize(V);float rim=pow(saturate(1.-abs(dot(n,v))),2.3);float glint=pow(saturate(dot(reflect(-v,n),normalize(float3(-.65,-.32,.69)))),9.);return (.22+1.85*rim+6.7*glint)*float3(.65,.84,1.);',args),'EMISSIVE_COLOR')
out(color((.055,.081,.095)),'BASE_COLOR');out(scalar(.11),'ROUGHNESS');out(scalar(.8),'SPECULAR');M.set_material_usage(mat,u.MaterialUsage.MATUSAGE_GEOMETRY_CACHE);save(mat)
gc.set_editor_property('materials',[mat]);assert E.save_loaded_asset(gc,False)
# The original bone and metal shaders have their own baked-in sheen: lower that too,
# otherwise they still appear front-lit when the bay's practical is switched off.
for layer in ('Cuirass','Bionics','Steel','Wire','Plate','Copper','Gum','Seam','AshHair','Fibres','Portrait','Cranium','Mandible','Axial','Tissue','Dermis','Dentition','GrilleCanines'):
    source=('M_Rail_Pale' if layer in ('Cranium','Mandible','Axial','Dentition','GrilleCanines') else 'M_Rail_Revenant')+layer
    src=asset(source);assert src,source
    name='M_Rail_Window'+layer
    mat=asset(name) if E.does_asset_exist(dst+'/'+name) else E.duplicate_asset(src.get_path_name().split('.')[0],dst+'/'+name)
    # Use the source's existing material expressions. The gain nodes are labelled for repeatable rebuilds.
    for prop,factor in [(P.MP_EMISSIVE_COLOR,.087 if layer=='GrilleCanines' else .045),
                        (P.MP_BASE_COLOR,.51)]:
        old=M.get_material_property_input_node(mat,prop)
        if not old or str(old.get_editor_property('desc')).startswith('Window attenuation'):continue
        gain=node(u.MaterialExpressionMultiply);gain.set_editor_property('desc','Window attenuation');assert M.connect_material_expressions(scalar(factor),'',gain,'B')
        M.connect_material_expressions(old,'',gain,'A');assert M.connect_material_property(gain,'',prop)
    save(mat)
print('EX47 SUCCESS')

