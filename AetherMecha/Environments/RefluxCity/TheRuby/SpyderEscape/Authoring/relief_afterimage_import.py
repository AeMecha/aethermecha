"""Optical materials, moving facial feelers, and the runner's isolated leg take."""
from pathlib import Path
import gzip,json,unreal as u
here=Path(__file__).resolve().parent
exec((here/'relief_overrun_import.py').read_text().split('tex=imp(')[0])
# Preserve the native iris mask, texture, pupil and eyelash geometry under low exposure.
for label,strength in [('RevenantMilkIris',3.9),('WindowMilkIris',13.5)]:
    mat=asset('M_Rail_'+label)
    field=M.get_material_property_input_node(mat,P.MP_EMISSIVE_COLOR)
    if str(field.get_editor_property('desc'))=='Low light iris':
        prev=M.get_inputs_for_material_expression(mat,field)[0]
        assert prev.get_class().get_name()=='MaterialExpressionCustom'
    else:prev=field
    scale=node(u.MaterialExpressionMultiply);scale.set_editor_property('desc','Low light iris')
    M.connect_material_expressions(prev,'',scale,'A');scale.set_editor_property('const_b',strength)
    out(scale,'EMISSIVE_COLOR')
    if field!=prev:M.delete_material_expression(mat,field)
    save(mat)

mat=make('MercuryFaceProbes');mat.set_editor_property('two_sided',True)
out(color((.135,.149,.158)),'BASE_COLOR');out(scalar(.93),'METALLIC');out(scalar(.184),'ROUGHNESS')
pins={'N':node(u.MaterialExpressionPixelNormalWS),'V':node(u.MaterialExpressionCameraVectorWS)}
out(custom("""float3 n=normalize(N),v=normalize(V);float f=pow(1.-saturate(abs(dot(n,v))),3.1);
float3 r=reflect(-v,n);float strip=exp(-pow((dot(r,normalize(float3(-.60,.39,.70)))-.68)*5.6,2.));
return float3(.62,.79,.92)*(.042+.71*f+.82*strip)+.18*pow(saturate(dot(r,normalize(float3(.31,-.55,.77)))),12.);""",pins),'EMISSIVE_COLOR')
M.set_material_usage(mat,u.MaterialUsage.MATUSAGE_GEOMETRY_CACHE);save(mat)
for prefix,end in [('Grille',96),('Walk',30),('Crawl',30)]:
    op=u.AbcImportSettings();op.import_type=u.AlembicImportType.GEOMETRY_CACHE
    cv=op.conversion_settings;cv.preset=u.AbcConversionPreset.CUSTOM;cv.scale=u.Vector(1,1,1);cv.rotation=u.Vector();op.conversion_settings=cv
    sm=op.sampling_settings;sm.frame_start=0;sm.frame_end=end;sm.skip_empty=False;op.sampling_settings=sm
    gc=op.geometry_cache_settings;gc.flatten_tracks=True;gc.compressed_position_precision=.008
    gc.motion_vectors=u.AbcGeometryCacheMotionVectorsImport.CALCULATE_MOTION_VECTORS_DURING_IMPORT;op.geometry_cache_settings=gc
    o=imp('GC_LockNine_'+prefix+'FaceProbes','.abc',op,u.AlembicImportFactory());o.set_editor_property('materials',[mat]);assert E.save_loaded_asset(o,False)

# An irregular surface stain accumulates in world space. The narrow wake follows
# the second pull, and the first volume stays behind on the concrete.
mat=make('CrossingCrimson');mat.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
mat.set_editor_property('translucency_lighting_mode',u.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
mat.set_editor_property('screen_space_reflections',True)
mat.set_editor_property('two_sided',True)
pins={'W':node(u.MaterialExpressionWorldPosition),'S':node(u.MaterialExpressionCollectionParameter,collection=asset('MPC_LockNineAtmosphere'),parameter_name='FilmSeconds')}
common="""float f=S*24.;float2 p=W.xy-float2(321.,295.);
float first=smoothstep(385.,402.,f), second=smoothstep(400.,421.,f);
float u=saturate((48.-p.y)/218.);
float bow=5.*sin(u*6.2)-18.*u+3.3*sin(u*10.6);
float width=(8.+15.*exp(-pow(abs(p.y-12.)/41.,2.))+6.3*exp(-pow(abs(p.y+61.)/29.,2.)))*(.30+.70*first);
float rip=1.25*sin(p.y*.21+.75*sin(p.x*.24))+.72*sin(p.y*.54+p.x*.18)+.33*sin(p.y*1.01-p.x*.37);
float run=1.-abs(p.x-bow+rip)/width;
float ends=min((29.+16.*first-p.y)/12.,(p.y+5.+71.*first+101.*second)/16.);
float trail=min(run,ends);
float2 v=(p-float2(8.,15.))/float2(33.*first+1.,31.*first+1.);
float pool=1.-length(v)+.05*sin(p.x*.31+p.y*.19)+.034*sin(p.y*.61);
float2 v2=(p-float2(-14.,-41.))/float2(18.*second+1.,37.*second+1.);
float lob=1.-length(v2)+.10*sin(p.y*.29);
float waves=sin(p.y*.17+p.x*.11+2.25*sin(p.x*.145)-S*2.7);
float ripple=sin(length((p-float2(2.,15.))*float2(.84,1.07))*.57-S*7.6);
float eddy=.5+.5*sin(.183*p.x+.094*p.y+2.55*waves+1.2*sin(.18*p.y+.07*p.x));
float margin=max(max(pool,trail),lob)+.085*waves+.055*sin(.53*p.y-.31*p.x+.3*S);
float thick=smoothstep(-.12,.85,margin);float flow=.52+.48*eddy;
"""
out(custom(common+'float rim=smoothstep(-.23,.47,margin);return step(385.,f)*rim*(.22+.65*thick+.065*eddy);',pins,1),'OPACITY')
out(custom(common+'return lerp(float3(.13,.017,.028),float3(.066,.003,.008),thick)*(.61+.63*eddy);',pins),'BASE_COLOR')
out(custom(common+'return float3(.051,.0015,.004)*(.24+.67*thick)*(.54+.69*eddy);',pins),'EMISSIVE_COLOR')
out(custom(common+'return .108+.15*(1.-thick)+.061*eddy;',pins,1),'ROUGHNESS')
out(custom(common+'return normalize(float3(.095*waves+.039*ripple,.085*ripple-.04*eddy,1.));',pins),'NORMAL')
out(scalar(.5),'SPECULAR');save(mat)
# Keep the breakup legible against orange dust in the ground-level insert.
mat=make('BoneIncandescence');mat.set_editor_property('two_sided',True)
pins={'P':node(u.MaterialExpressionWorldPosition),'F':node(u.MaterialExpressionFresnel,exponent=2.1),
      'S':node(u.MaterialExpressionCollectionParameter,collection=asset('MPC_LockNineAtmosphere'),parameter_name='FilmSeconds'),
      'At':node(u.MaterialExpressionScalarParameter,parameter_name='Arrival',use_custom_primitive_data=True,primitive_data_index=0)}
out(color((.23,.15,.095)),'BASE_COLOR');out(scalar(.59),'ROUGHNESS')
out(custom("""float age=max(0.,S*24.-At);float grain=.5+.5*sin(dot(P,float3(.16,.073,.211))+2.*sin(dot(P,float3(.15,.14,-.06))));
float k=(.42+.58*grain)*(.72+.46*F)*(1.-smoothstep(7.+2.*grain,23.,age));
return float3(.19,.047,.014)+float3(5.8,2.75,.94)*k;""",pins),'EMISSIVE_COLOR')
M.set_material_usage(mat,u.MaterialUsage.MATUSAGE_GEOMETRY_CACHE);save(mat)

base=asset('A_VR_Resident14');name='A_LockNine_DragLegs'
an=asset(name) if E.does_asset_exist(dst+'/'+name) else E.duplicate_asset(base.get_path_name().split('.')[0],dst+'/'+name)
with gzip.open(D/'LockNine_DragLegs.json.gz','rt') as stream:tracks=json.load(stream)
ctl=an.controller;ctl.open_bracket('Two pulls through the gutter',False)
for bone,rows in tracks.items():
    args=(bone,[u.Vector(*r[:3]) for r in rows],[u.Quat(*r[3:7]) for r in rows],[u.Vector(*r[7:]) for r in rows],False)
    if not ctl.set_bone_track_keys(*args):
        ctl.add_bone_curve(bone,False);assert ctl.set_bone_track_keys(*args),bone
ctl.close_bracket(False);assert E.save_loaded_asset(an,False)
print('AFTERIMAGE ASSETS READY')
