from pathlib import Path
import unreal as u
here=Path(__file__).resolve().parent
exec((here/'relief_overrun_import.py').read_text().split('tex=imp(')[0])
mat=make('ConcretePowder');mat.set_editor_property('two_sided',True)
mat.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
mat.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
uv=node(u.MaterialExpressionTextureCoordinate)
seed=node(u.MaterialExpressionScalarParameter,parameter_name='Billow',use_custom_primitive_data=True,primitive_data_index=0)
time=node(u.MaterialExpressionTime)
noise="""float2 p=(UV-.5)*2.;float2 x=p*2.6+float2(K*2.5,K+S*.46);
float fb=0.,w=.55;
for(int i=0;i<5;++i){float2 a=floor(x),h=frac(x);h=h*h*(3.-2.*h);
float4 z=frac(sin(dot(a,float2(127.1,311.7))+float4(0.,127.1,311.7,438.8))*43758.5453);
fb+=w*lerp(lerp(z.x,z.y,h.x),lerp(z.z,z.w,h.x),h.y); x=x*2.07+float2(13.,8.4);w*=.51;}
"""
pins={'UV':uv,'S':time,'K':seed}
out(custom(noise+'float rim=1.-length(p)+.49*(fb-.54);return .72*smoothstep(.015,.62,rim)*smoothstep(.16,.64,fb);',pins,1),'OPACITY')
out(custom(noise+'return lerp(float3(.14,.125,.112),float3(.44,.407,.357),fb)*(.89+.19*p.y);',pins),'EMISSIVE_COLOR')
save(mat)
op=u.AbcImportSettings();op.import_type=u.AlembicImportType.GEOMETRY_CACHE
cv=op.conversion_settings;cv.preset=u.AbcConversionPreset.CUSTOM;cv.scale=u.Vector(1,1,1);cv.rotation=u.Vector();op.conversion_settings=cv
sm=op.sampling_settings;sm.frame_start=0;sm.frame_end=38;sm.skip_empty=False;op.sampling_settings=sm
gc=op.geometry_cache_settings;gc.flatten_tracks=True;gc.compressed_position_precision=.042
gc.motion_vectors=u.AbcGeometryCacheMotionVectorsImport.CALCULATE_MOTION_VECTORS_DURING_IMPORT;op.geometry_cache_settings=gc
cache=imp('GC_LockNine_CeilingSediment','.abc',op,u.AlembicImportFactory())
cache.set_editor_property('materials',[asset('M_Rail_Dust')]);assert E.save_loaded_asset(cache,False)
print('EX47 SUCCESS')

