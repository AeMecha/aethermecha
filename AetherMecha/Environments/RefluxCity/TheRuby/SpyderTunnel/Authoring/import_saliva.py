"""Import the close-up fluid cache, wet material and its full-resolution audio."""
from pathlib import Path
import unreal as u

def install():
    src=Path(__file__).resolve().parents[1]/'Source'
    B='/Game/AetherMecha/Cinematics/RefluxCity/SpyderTunnel'
    E=u.EditorAssetLibrary;M=u.MaterialEditingLibrary
    tools=u.AssetToolsHelpers.get_asset_tools()
    def task(path,dest,factory=None,options=None):
        t=u.AssetImportTask();t.filename=str(path);t.destination_name=path.stem;t.destination_path=B+'/'+dest;t.automated=True;t.replace_existing=True;t.save=True
        if factory:t.factory=factory
        if options:t.options=options
        tools.import_asset_tasks([t]);asset=E.load_asset(t.destination_path+'/'+path.stem);assert asset;return asset
    settings=u.AbcImportSettings();settings.import_type=u.AlembicImportType.GEOMETRY_CACHE
    conv=settings.conversion_settings;conv.preset=u.AbcConversionPreset.CUSTOM;conv.scale=u.Vector(1,1,1);conv.rotation=u.Vector();settings.conversion_settings=conv
    sample=settings.sampling_settings;sample.frame_start=0;sample.frame_end=64;sample.skip_empty=False;settings.sampling_settings=sample
    opts=settings.geometry_cache_settings;opts.flatten_tracks=True;opts.compressed_position_precision=.004
    opts.motion_vectors=u.AbcGeometryCacheMotionVectorsImport.CALCULATE_MOTION_VECTORS_DURING_IMPORT;settings.geometry_cache_settings=opts
    water=task(src/'GC_Crimstalker_FallingSaliva.abc','Set',u.AlembicImportFactory(),settings)
    name='M_Stalker_FreshSaliva';p=B+'/Set/'+name
    m=E.load_asset(p) if E.does_asset_exist(p) else tools.create_asset(name,B+'/Set',u.Material,u.MaterialFactoryNew())
    M.delete_all_material_expressions(m);m.set_editor_property('used_with_geometry_cache',True);m.set_editor_property('two_sided',False)
    m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
    m.set_editor_property('translucency_lighting_mode',u.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
    def node(k):return M.create_material_expression(m,k)
    def connect(o,p):assert M.connect_material_property(o,'',getattr(u.MaterialProperty,'MP_'+p))
    for prop,val in [('ROUGHNESS',.11),('SPECULAR',.83)]:
        v=node(u.MaterialExpressionConstant);v.r=val;connect(v,prop)
    col=node(u.MaterialExpressionConstant3Vector);col.constant=u.LinearColor(.19,.105,.085,1);connect(col,'BASE_COLOR')
    def directional(code,width,prop):
        expr=node(u.MaterialExpressionCustom);pins=[]
        inputs=[('N',u.MaterialExpressionPixelNormalWS),('V',u.MaterialExpressionCameraVectorWS),('P',u.MaterialExpressionWorldPosition)]
        for label,_ in inputs:
            pin=u.CustomInput();pin.set_editor_property('input_name',label);pins.append(pin)
        expr.set_editor_property('inputs',pins);expr.set_editor_property('output_type',getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+str(width)))
        expr.set_editor_property('code',code)
        for label,kind in inputs:assert M.connect_material_expressions(node(kind),'',expr,label)
        connect(expr,prop)
    directional('float edge=pow(1.-abs(dot(normalize(N),normalize(V))),1.65);float above=smoothstep(15.,19.,P.z);return lerp(.30,.50,above)+(.25+.10*above)*edge;',1,'OPACITY')
    directional('float3 n=normalize(N),v=normalize(V);float rim=pow(1.-abs(dot(n,v)),3.25);float strip=pow(saturate(dot(reflect(-v,n),normalize(float3(-.48,.70,.50)))),13.);float upper=smoothstep(15.,19.,P.z);float glaze=exp(-pow((n.x+.43*n.y)/.275,2.))*(.36+.64*abs(n.y))*(.04+.96*pow(saturate(1.-abs(n.z)),.55));return (.035+rim*lerp(.49,1.13,upper))*float3(.97,.68,.61)+(glaze*1.10+strip*1.90)*float3(1.74,1.19,1.08);',3,'EMISSIVE_COLOR')
    M.layout_material_expressions(m);M.recompile_material(m);assert E.save_loaded_asset(m,False)
    water.set_editor_property('materials',[m]);assert E.save_loaded_asset(water,False)
    for name in ('Air','Dread','Saliva'):
        task(src/('Hunt_'+name+'.wav'),'Audio')
    print('SALIVA CACHE AND SOUND READY')
if __name__=='__main__':install();print('EX47 SUCCESS')
