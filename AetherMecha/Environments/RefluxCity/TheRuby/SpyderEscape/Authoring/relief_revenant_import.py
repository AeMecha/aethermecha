"""Import separately articulated meshes for the half-human walkers and their grille double."""
from pathlib import Path
import sys,unreal as u
here=Path(__file__).resolve().parent;sys.path.insert(0,str(here))
exec((here/'relief_overrun_import.py').read_text().split('tex=imp(')[0])
u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
texture=imp('T_Revenant_Portrait','.png')
spec={'Bionics':((.25,.246,.226),.88,.28),'Steel':((.235,.247,.258),.82,.32),'Wire':((.054,.048,.048),.68,.39),
      'Plate':((.105,.087,.073),.73,.47),'Copper':((.32,.21,.105),.77,.41),
      'Tissue':((.32,.225,.196),.015,.56),'Seam':((.238,.137,.113),.025,.37),
      'Gum':((.19,.061,.058),.015,.37),'AshHair':((.115,.106,.101),.08,.48),'Fibres':((.34,.322,.294),.09,.46),
      'Portrait':((.51,.47,.44),.06,.48)}
spec['Cuirass']=((.18,.199,.208),.83,.305)
spec.update({'Dermis':((.425,.242,.212),.012,.47),'LensMount':((.105,.074,.069),.87,.23),'Scarlet':((.63,.014,.006),.18,.15)})
materials={}
for label,(rgb,metal,rough) in spec.items():
    mat=make('Revenant'+label);mat.set_editor_property('two_sided',True)
    pos=node(u.MaterialExpressionLocalPosition);normal=node(u.MaterialExpressionPixelNormalWS)
    if label=='Portrait':
        tex=node(u.MaterialExpressionTextureSample,texture=texture)
        out(custom('return T.rgb*.89;',{'T':tex}),'BASE_COLOR')
        out(custom('return T.rgb*.012;',{'T':tex}),'EMISSIVE_COLOR')
    else:
        out(custom('float g=.5+.5*sin(dot(Q,float3(6.3,.58,1.4))+.75*sin(dot(Q,float3(2.6,1.2,.77))));return C*(.78+.22*g);',{'Q':pos,'C':color(rgb)}),'BASE_COLOR')
        if label in ('Tissue','Seam','Dermis'):
            grain=node(u.MaterialExpressionNoise,scale=1.25,levels=4)
            M.connect_material_expressions(pos,'',grain,'Position')
            out(custom("float vein=(1.-smoothstep(.014,.09,abs(sin(Q.z*.24+Q.x*.75+2.2*G))))*smoothstep(-.22,.61,G);return C*(.87+.14*G)-vein*float3(.060,.072,.052);",{'C':color(rgb),'Q':pos,'G':grain}),'BASE_COLOR')
        if label=='Dermis':
            grain=node(u.MaterialExpressionNoise,scale=.38,levels=4)
            M.connect_material_expressions(pos,'',grain,'Position')
            out(custom("float fiss=1.-smoothstep(.021,.115,abs(sin(.48*Q.x+.17*Q.z+2.4*G)));float mask=smoothstep(.18,.55,G);return lerp(C*float3(.83,.88,.90),float3(.089,.054,.052),saturate(mask*.78+fiss*.48*mask));",{'C':color(rgb),'Q':pos,'G':grain}),'BASE_COLOR')
        if label in ('Plate','Steel','Cuirass'):
            dirt=node(u.MaterialExpressionNoise,scale=.64,levels=3)
            M.connect_material_expressions(pos,'',dirt,'Position')
            out(custom("float chip=smoothstep(.42,.70,G);float scoring=pow(saturate(.5+.5*sin(dot(Q,float3(.71,1.22,10.1))+G*8.2)),15.)*smoothstep(.06,.54,G);return C*(.62+.34*G)+chip*float3(.085,.057,.032)+scoring*.032;",{'C':color(rgb),'Q':pos,'G':dirt}),'BASE_COLOR')
        if label=='Scarlet':out(color((4.2,.012,.006)),'EMISSIVE_COLOR')
        if label in ('Steel','Wire','Plate','Copper','LensMount'):
            out(custom('float3 n=normalize(N);float edge=pow(saturate(dot(n,normalize(float3(-.48,.28,.83)))),6.);return C*(.035+.24*edge);',{'C':color(rgb),'N':normal}),'EMISSIVE_COLOR')
        elif label=='Cuirass':
            view=node(u.MaterialExpressionCameraVectorWS)
            out(custom("float3 n=normalize(N),r=reflect(-normalize(V),n);float edge=1.-abs(dot(n,normalize(V)));float strip=exp(-pow((dot(r,normalize(float3(-.42,.76,.49)))-.63)*9.,2));return float3(.16,.19,.22)*(.21+.94*strip+.64*edge*edge);",{'N':normal,'V':view}),'EMISSIVE_COLOR')
        elif label=='Bionics':
            view=node(u.MaterialExpressionCameraVectorWS)
            out(custom("float3 n=normalize(N),r=reflect(-normalize(V),n);float soft=pow(saturate(dot(n,normalize(float3(-.36,.58,.73)))),3.);float glint=pow(saturate(dot(r,normalize(float3(-.69,.31,.65)))),9.);return (.034+.24*soft+.38*glint)*float3(.91,.92,.88);",{'N':normal,'V':view}),'EMISSIVE_COLOR')
        elif label in ('Fibres','AshHair'):out(color(tuple(c*.037 for c in rgb)),'EMISSIVE_COLOR')
    out(scalar(metal),'METALLIC');out(scalar(rough),'ROUGHNESS')
    M.set_material_usage(mat,u.MaterialUsage.MATUSAGE_GEOMETRY_CACHE);save(mat);materials[label]=mat
for label in ('Cranium','Mandible','Dentition','Axial','FluidCanines','GrilleCanines'):
    materials[label]=asset('M_Rail_Pale'+label);assert materials[label],label
for layer in ('Sclera','Liner','MilkIris','Catchlight'):
    image=imp('T_Revenant_'+layer,'.png')
    for grille in (False, True):
        mat=make(('Window' if grille else 'Revenant')+layer)
        mat.set_editor_property('two_sided',True)
        mat.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED)
        mat.set_editor_property('opacity_mask_clip_value',.18 if layer=='Liner' else .24)
        tex=node(u.MaterialExpressionTextureSample,texture=image)
        strength={'Liner':.19,'Sclera':.60,'MilkIris':.75,'Catchlight':.65}[layer]
        out(custom('return C.rgb*G;',{'C':tex,'G':scalar(strength)}),'BASE_COLOR')
        assert M.connect_material_property(tex,'A',P.MP_OPACITY_MASK)
        out(scalar(.35 if layer=='MilkIris' else .54),'ROUGHNESS')
        # Keep the dark pupil and limbal ring. Only the pale iris emits light.
        emission={'MilkIris':.82 if grille else .68,'Catchlight':.26,'Sclera':.015,'Liner':.001}[layer]
        out(custom('float l=dot(C.rgb,float3(.2126,.7152,.0722));return G*smoothstep(.045,.38,l)*C.rgb*float3(.96,.985,1.);',
                   {'C':tex,'G':scalar(emission)}),'EMISSIVE_COLOR')
        M.set_material_usage(mat,u.MaterialUsage.MATUSAGE_GEOMETRY_CACHE);save(mat)
        if not grille:materials[layer]=mat
for layer,mat in materials.items():
    op=u.AbcImportSettings();op.import_type=u.AlembicImportType.GEOMETRY_CACHE
    cv=op.conversion_settings;cv.preset=u.AbcConversionPreset.CUSTOM;cv.scale=u.Vector(1,1,1);cv.rotation=u.Vector();op.conversion_settings=cv
    sm=op.sampling_settings;sm.frame_start=0;sm.frame_end=30;sm.skip_empty=False;op.sampling_settings=sm
    gc=op.geometry_cache_settings;gc.flatten_tracks=True;gc.compressed_position_precision=.021;gc.motion_vectors=u.AbcGeometryCacheMotionVectorsImport.CALCULATE_MOTION_VECTORS_DURING_IMPORT;op.geometry_cache_settings=gc
    for prefix in ('GC_Revenant_','GC_RevenantCrawl_'):
        if not (D/(prefix+layer+'.abc')).exists():continue
        o=imp(prefix+layer,'.abc',op,u.AlembicImportFactory());o.set_editor_property('materials',[mat]);assert E.save_loaded_asset(o,False)
    if layer in ('FluidCanines','GrilleCanines','LensMount','Scarlet'):continue
    op=u.FbxImportUI();op.automated_import_should_detect_type=False;op.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH
    op.import_as_skeletal=False;op.import_materials=False;op.import_textures=False;op.static_mesh_import_data.combine_meshes=True;op.static_mesh_import_data.auto_generate_collision=False
    o=imp('SM_Revenant_'+layer,'.fbx',op);o.set_material(0,mat);assert E.save_loaded_asset(o,False)
print('EX47 SUCCESS')

