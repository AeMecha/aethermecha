"""Build the groom and tooth finishes and import the fitted performance caches."""
from pathlib import Path
import unreal as u
here=Path(__file__).resolve().parent
exec((here/'relief_overrun_import.py').read_text().split('tex=imp(')[0])
for layer,base,rough in [('Mantle',(.152,.14,.133),.55),('Parting',(.124,.111,.109),.57),('CutSteel',(.35,.42,.46),.185)]:
    for grille in (False,True):
        mat=make(('Grille' if grille else 'Walk')+layer)
        mat.set_editor_property('two_sided',True)
        p=node(u.MaterialExpressionLocalPosition);n=node(u.MaterialExpressionPixelNormalWS);v=node(u.MaterialExpressionCameraVectorWS)
        if layer=='CutSteel':
            out(color(base),'BASE_COLOR');out(scalar(.90),'METALLIC')
            strength=.68 if grille else .47
            expr="""float3 r=reflect(-normalize(V),normalize(N));float slit=exp(-pow(abs(dot(r,normalize(float3(-.43,.53,.72)))-.38)*7.,2.));
            return float3(.68,.82,.95)*G*(.034+.89*slit+.18*pow(1.-saturate(abs(dot(normalize(N),normalize(V)))),3.));"""
            out(custom(expr,{'V':v,'N':n,'G':scalar(strength)}),'EMISSIVE_COLOR')
        else:
            out(color(base),'BASE_COLOR')
            gain=(.30 if grille else .64)*(1. if layer=='Parting' else 1.10)
            expr="""float3 n=normalize(N),v=normalize(V);
            float edge=pow(1.-saturate(abs(dot(n,v))),3.);
            float grazing=pow(saturate(abs(dot(n,normalize(float3(-.46,-.50,.73))))),5.);
            return C*G*(.17+.36*edge+.36*grazing);"""
            out(custom(expr,{'V':v,'N':n,'C':color((.32,.36,.39)),'G':scalar(gain)}),'EMISSIVE_COLOR')
            out(scalar(.30),'SPECULAR')
        out(scalar(rough),'ROUGHNESS');M.set_material_usage(mat,u.MaterialUsage.MATUSAGE_GEOMETRY_CACHE);save(mat)
        for variant in (('Grille',) if grille else ('Walk','Crawl') if layer=='CutSteel' else ('Walk',)):
            frames=96 if grille and layer!='CutSteel' else 30
            op=u.AbcImportSettings();op.import_type=u.AlembicImportType.GEOMETRY_CACHE
            cv=op.conversion_settings;cv.preset=u.AbcConversionPreset.CUSTOM;cv.scale=u.Vector(1,1,1);cv.rotation=u.Vector();op.conversion_settings=cv
            sm=op.sampling_settings;sm.frame_start=0;sm.frame_end=frames;sm.skip_empty=False;op.sampling_settings=sm
            gc=op.geometry_cache_settings;gc.flatten_tracks=True;gc.compressed_position_precision=.008
            gc.motion_vectors=u.AbcGeometryCacheMotionVectorsImport.CALCULATE_MOTION_VECTORS_DURING_IMPORT;op.geometry_cache_settings=gc
            ob=imp('GC_LockNine_'+variant+layer,'.abc',op,u.AlembicImportFactory());ob.set_editor_property('materials',[mat])
            assert E.save_loaded_asset(ob,False)
print('CROWN READY')
