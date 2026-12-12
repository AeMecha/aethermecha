"""Build the persisted chase geometry, flowing flood and reusable contact caches."""
from pathlib import Path
import unreal as u
S=Path(__file__).resolve().parents[1]/'Source';C='/Game/AetherMecha/Cinematics/RefluxCity';B=C+'/SpyderEscape';D=B+'/Set';E=u.EditorAssetLibrary;T=u.AssetToolsHelpers.get_asset_tools();M=u.MaterialEditingLibrary
def load(p):
    ob=E.load_asset(p);assert ob,p;return ob
def mat(n):
    p=D+'/M_Pursuit_'+n
    m=load(p) if E.does_asset_exist(p) else T.create_asset('M_Pursuit_'+n,D,u.Material,u.MaterialFactoryNew())
    M.delete_all_material_expressions(m);m.set_editor_property('two_sided',True);m.set_editor_property('used_with_geometry_cache',True);return m
def node(cl,**props):
    k=M.create_material_expression(m,cl)
    for a,b in props.items():k.set_editor_property(a,b)
    return k
def prop(n,p):assert M.connect_material_property(n,'',getattr(u.MaterialProperty,'MP_'+p))
def num(v):return node(u.MaterialExpressionConstant,r=v)
def col(v):return node(u.MaterialExpressionConstant3Vector,constant=u.LinearColor(*v,1))
def code(src,ins,width):
    n=node(u.MaterialExpressionCustom,code=src,output_type=getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+str(width)));pins=[]
    for name in ins:
        p=u.CustomInput();p.set_editor_property('input_name',name);pins.append(p)
    n.set_editor_property('inputs',pins)
    for name,expr in ins.items():assert M.connect_material_expressions(expr,'',n,name)
    return n
def save(m):M.recompile_material(m);assert E.save_loaded_asset(m,False)
for n,base,metal,rough in [('Hide',(.032,.020,.018),.05,.61),('Marrow',(.062,.044,.037),.04,.66),('Alloy',(.073,.075,.084),.70,.45),('Eyes',(.65,.013,.004),.03,.34),('ColdLens',(.030,.059,.065),.18,.29),('RedGlass',(.043,.001,.001),.13,.30),('Feelers',(.30,.31,.32),.91,.21)]:
    m=mat(n);prop(col(base),'BASE_COLOR');prop(num(metal),'METALLIC');prop(num(rough),'ROUGHNESS')
    if n in ('Hide','Marrow'):
        # Pigment lives in creature-local space as each hunter crosses the utility pools.
        local=node(u.MaterialExpressionTransformPosition,transform_source_type=u.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_WORLD,transform_type=u.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_LOCAL)
        assert M.connect_material_expressions(node(u.MaterialExpressionWorldPosition),'',local,'')
        pigment=code('float a=sin(P.z*.57+2.1*sin(P.x*.31)+sin(P.y*.64));float b=sin(P.y*.89+sin(P.z*1.1)+P.x*.24);float fissure=smoothstep(.92,.998,abs(a))*smoothstep(.05,.75,b);float grain=.5+.5*sin(P.x*2.8+sin(P.y*.65)+P.z*1.8);return C*(.65+.27*grain+.21*b)*(1-.59*fissure);',{'P':local,'C':col(base)},3);prop(pigment,'BASE_COLOR')
    if n in ('Hide','Marrow','Alloy'):
        # Keep the metal and flesh of the trunk out of the broad specular lobe.
        prop(num(.21),'SPECULAR')
        if n=='Alloy':
            local=node(u.MaterialExpressionTransformPosition,transform_source_type=u.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_WORLD,transform_type=u.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_LOCAL)
            assert M.connect_material_expressions(node(u.MaterialExpressionWorldPosition),'',local,'')
        ins={'L':local,'W':node(u.MaterialExpressionWorldPosition),'V':node(u.MaterialExpressionCameraVectorWS),'N':node(u.MaterialExpressionPixelNormalWS)}
        # A wet edge follows the distal limbs. Its mask excludes the ribs, skull and shoulders.
        limb_glint='''
float distal=smoothstep(32.,53.,abs(L.x))*(1.-smoothstep(64.,93.,L.z));
float3 n=normalize(N),v=normalize(V),r=reflect(-v,n);
float edge=pow(1.-abs(dot(n,v)),2.9);
float cold=exp(-pow((r.z-.20+.22*r.x)/.22,2.));
float lateral=exp(-pow((r.x+.31*r.y+.36)/.22,2.));
float pool=.45+.55*pow(.5+.5*cos(W.y*.011+W.x*.015),2.);
return distal*pool*((.024+.34*edge)*float3(.40,.49,.52)+cold*(.11+.19*edge)*float3(.47,.52,.57)+.15*lateral*float3(.59,.092,.047));
'''
        prop(code(limb_glint,ins,3),'EMISSIVE_COLOR')
    if n in ('Eyes','ColdLens','RedGlass'):
        emit={'Eyes':(2.35,.0030,.0019),'ColdLens':(.039,.115,.143),'RedGlass':(.38,.009,.0025)}
        if n=='Eyes':
            prop(code('float hot=pow(abs(dot(normalize(N),normalize(V))),3.5);return float3(.78+1.62*hot,.0018+.006*hot*hot,.0013+.0017*hot);',{'N':node(u.MaterialExpressionPixelNormalWS),'V':node(u.MaterialExpressionCameraVectorWS)},3),'EMISSIVE_COLOR')
        else:prop(col(emit[n]),'EMISSIVE_COLOR')
    if n=='Feelers':
        # Broken grazing reflections describe the curvature even between practical light pools.
        args={'V':node(u.MaterialExpressionCameraVectorWS),'N':node(u.MaterialExpressionPixelNormalWS)}
        prop(code('float3 n=normalize(N),v=normalize(V),r=reflect(-v,n);float rim=pow(1-abs(dot(n,v)),2.7);float cold=exp(-pow((r.z-.32+.14*r.x)/.21,2.));float warm=exp(-pow((r.x+.35*r.y+.46)/.17,2.));return (.095+1.0*cold+.46*rim)*float3(.46,.56,.62)+.53*warm*float3(.66,.13,.074);',args,3),'EMISSIVE_COLOR')
    save(m)
m=mat('Flood');prop(col((.028,.046,.051)),'BASE_COLOR');prop(num(.24),'ROUGHNESS');prop(num(.36),'METALLIC');prop(num(.64),'SPECULAR')
pos=node(u.MaterialExpressionWorldPosition);time=node(u.MaterialExpressionTime)
normal=code('float2 q=P.xy;float a=q.x*.043+q.y*.027+T*1.43,b=q.y*.069-q.x*.031-T*1.10,c=q.x*.16+q.y*.08+sin(q.y*.042+T);float2 k=float2(.083*cos(a)-.048*cos(b)+.036*cos(c),.079*cos(b)+.043*cos(a)+.024*cos(c));return normalize(float3(k,1));',{'P':pos,'T':time},3)
m.set_editor_property('tangent_space_normal',False);prop(normal,'NORMAL');save(m)
m=mat('Spray');m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT);m.set_editor_property('translucency_lighting_mode',u.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
prop(col((.12,.19,.21)),'BASE_COLOR');prop(num(.12),'ROUGHNESS');prop(num(.8),'SPECULAR')
ins={'N':node(u.MaterialExpressionPixelNormalWS),'V':node(u.MaterialExpressionCameraVectorWS)}
prop(code('float r=pow(1-abs(dot(normalize(N),normalize(V))),2.3);return .28+.38*r;',ins,1),'OPACITY')
prop(code('float3 n=normalize(N),v=normalize(V);float r=pow(1-abs(dot(n,v)),2.6);float h=pow(saturate(dot(reflect(-v,n),normalize(float3(-.25,.70,.67)))),19.);return float3(.115,.19,.225)*(.39+1.65*r)+h*float3(.63,.51,.40);',ins,3),'EMISSIVE_COLOR');save(m)
def imp(file,opt,factory=None):
    t=u.AssetImportTask();t.filename=str(file);t.destination_path=D;t.destination_name=file.stem;t.automated=t.replace_existing=t.save=True;t.options=opt
    if factory:t.factory=factory
    T.import_asset_tasks([t]);return load(D+'/'+file.stem)
u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
op=u.FbxImportUI()
for k,v in dict(automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH,import_as_skeletal=False,import_materials=False,import_textures=False).items():op.set_editor_property(k,v)
op.static_mesh_import_data.set_editor_property('combine_meshes',True);op.static_mesh_import_data.set_editor_property('auto_generate_collision',False)
for f in sorted(S.glob('SM_Pursuit_*.fbx')):
    ob=imp(f,op)
    for j,sl in enumerate(ob.static_materials):
        n=str(sl.material_slot_name)
        p=D+'/M_Pursuit_'+n if n in ('RedGlass','ColdLens','Flood') else (D+'/M_Runner_'+n if n in ('Ivory','Alloy') else C+'/SpyderTunnel/Set/M_Sump_'+n)
        ob.set_material(j,load(p))
    assert E.save_loaded_asset(ob,False)
for n,frames,material in [('Pack_'+k,16,k) for k in ('Hide','Marrow','Alloy','Eyes','Feelers')]+[('Runner_Impact',21,'Spray')]+[('Pack_Reach%02d'%i,972,'Feelers') for i in (1,2,3,7)]:
    opt=u.AbcImportSettings();opt.import_type=u.AlembicImportType.GEOMETRY_CACHE;cv=opt.conversion_settings;cv.preset=u.AbcConversionPreset.CUSTOM;cv.scale=u.Vector(1,1,1);cv.rotation=u.Vector();opt.conversion_settings=cv
    sm=opt.sampling_settings;sm.frame_start=0;sm.frame_end=frames;sm.skip_empty=False;opt.sampling_settings=sm
    gc=opt.geometry_cache_settings;gc.flatten_tracks=True;gc.compressed_position_precision=.032;gc.motion_vectors=u.AbcGeometryCacheMotionVectorsImport.CALCULATE_MOTION_VECTORS_DURING_IMPORT;opt.geometry_cache_settings=gc
    ob=imp(S/('GC_'+n+'.abc'),opt,u.AlembicImportFactory());ob.set_editor_property('materials',[load(D+'/M_Pursuit_'+material)]);assert E.save_loaded_asset(ob,False);print('CACHE',n)
print('EX47 SUCCESS')

