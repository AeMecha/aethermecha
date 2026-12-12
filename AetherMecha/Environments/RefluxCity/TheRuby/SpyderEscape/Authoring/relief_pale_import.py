"""Lock Nine's chalk-faced and steel-ribbed crawler family and Wren's performances."""
from pathlib import Path
import gzip,json,sys
import unreal as u
here=Path(__file__).resolve().parent;sys.path.insert(0,str(here))
exec((here/'relief_overrun_import.py').read_text().split('tex=imp(')[0])
from relief_contact_precision import apply as keep_keys
from relief_pilot_glass import build as glass
def surfaces():
    global mat
    values={
        'Ceramic':((.38,.31,.235),.19,.43),
        'Porcelain':((.42,.335,.285),.08,.49),
        'Hide':((.065,.057,.065),.24,.43),
        'Marrow':((.23,.193,.16),.29,.37),
        'Alloy':((.145,.156,.167),.82,.27),
        'Eye':((.33,.42,.39),.08,.18),
        'DarkIris':((.027,.047,.041),.22,.15),
        'Fibres':((.56,.51,.46),.12,.38)}
    texture=imp('T_Pale_Portrait','.png')
    values.update({'Axial':((.41,.35,.28),.035,.57),'Cranium':((.42,.35,.27),.035,.52),
                   'Mandible':((.40,.32,.25),.035,.54),'Dentition':((.58,.49,.37),.025,.33),
                   'FluidCanines':((.45,.50,.55),.92,.095),'GrilleCanines':((.45,.50,.55),.92,.095)})
    values['Tissue']=((.113,.079,.080),.10,.43)
    values['Portrait']=((.42,.38,.36),.035,.48)
    for layer,(rgb,metal,rough) in values.items():
        mat=make('Pale'+layer);mat.set_editor_property('two_sided',True)
        local=node(u.MaterialExpressionLocalPosition)
        pins={'Pos':local,'C':color(rgb)}
        if layer in ('Ceramic','Porcelain'):
            code="""float3 p=Pos*.34;float a=sin(p.x+.75*sin(p.y*1.4))+sin(p.z*.87+p.y*.35)+.28*sin(2.7*p.y+.7*p.x);
float fissure=(1.-smoothstep(.012,.082,abs(a)))*smoothstep(-.55,.18,sin(p.x*.73+p.z*.46));
float dust=.90+.07*sin(dot(p,float3(.57,.73,.31)))+.035*sin(dot(p,float3(6.1,3.7,8.4)));
return C*dust*(1.-.76*fissure);"""
        else:
            code="return C*(.87+.09*sin(dot(Pos,float3(.66,.49,.19)))+.04*cos(dot(Pos,float3(2.1,.37,1.18))));"
        out(custom(code,pins),'BASE_COLOR');out(scalar(metal),'METALLIC');out(scalar(rough),'ROUGHNESS')
        out(scalar(.43),'SPECULAR')
        glow={'Fibres':(.032,.033,.035),'Porcelain':(.019,.016,.015),'Ceramic':(.020,.017,.015),'Eye':(.18,.26,.22)}.get(layer)
        if glow:out(color(glow),'EMISSIVE_COLOR')
        if layer in ('Axial','Cranium','Mandible','Dentition'):
            # Trabecular pits and small mottled pores, below the scale of the orbital rim.
            noise=node(u.MaterialExpressionNoise,scale=2.2,levels=3)
            M.connect_material_expressions(local,'',noise,'Position')
            out(custom('float pit=smoothstep(.44,.9,N);return C*(.83+.18*N-.24*pit);',{'C':color(rgb),'N':noise}),'BASE_COLOR')
            out(custom('return saturate(R+.10*N);',{'R':scalar(rough),'N':noise},1),'ROUGHNESS')
            out(color(tuple(c*.033 for c in rgb)),'EMISSIVE_COLOR')
        if layer in ('FluidCanines','GrilleCanines'):
            # Broad wet return plus two narrow strips on the moving meniscus.
            # World-space lighting follows the bends in each actual strand.
            inputs={'N':node(u.MaterialExpressionPixelNormalWS),'V':node(u.MaterialExpressionCameraVectorWS)}
            out(custom('float3 n=normalize(N),v=normalize(V),r=reflect(-v,n);float rim=pow(1.-abs(dot(n,v)),3.);float strip=pow(saturate(dot(r,normalize(float3(-.61,.42,.64)))),14.);float flank=pow(saturate(dot(n,normalize(float3(.68,-.25,.69)))),10.);return (.10*rim+.69*strip+.37*flank)*float3(.83,.91,1.0)+.022;',inputs),'EMISSIVE_COLOR')
        if layer=='Portrait':
            mat.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED)
            mat.set_editor_property('opacity_mask_clip_value',.34)
            albedo=node(u.MaterialExpressionTextureSample,texture=texture)
            out(custom("return C.rgb*float3(.81,.86,.91);",{'C':albedo}),'BASE_COLOR')
            M.connect_material_property(albedo,'A',u.MaterialProperty.MP_OPACITY_MASK)
            out(custom("return C.rgb*.074;",{'C':albedo}),'EMISSIVE_COLOR')
        M.set_material_usage(mat,u.MaterialUsage.MATUSAGE_GEOMETRY_CACHE);save(mat)
        opt=u.AbcImportSettings();opt.import_type=u.AlembicImportType.GEOMETRY_CACHE
        cv=opt.conversion_settings;cv.preset=u.AbcConversionPreset.CUSTOM;cv.scale=u.Vector(1,1,1);cv.rotation=u.Vector();opt.conversion_settings=cv
        sm=opt.sampling_settings;sm.frame_start=0;sm.frame_end=16;sm.skip_empty=False;opt.sampling_settings=sm
        gc=opt.geometry_cache_settings;gc.flatten_tracks=True;gc.compressed_position_precision=.026;gc.motion_vectors=u.AbcGeometryCacheMotionVectorsImport.CALCULATE_MOTION_VECTORS_DURING_IMPORT;opt.geometry_cache_settings=gc
        if not (D/('GC_Pale_'+layer+'.abc')).exists():continue
        ob=imp('GC_Pale_'+layer,'.abc',opt,u.AlembicImportFactory());ob.set_editor_property('materials',[mat]);assert E.save_loaded_asset(ob,False)
        if layer in ('Fibres','Eye','DarkIris','Porcelain','Portrait','Cranium','Mandible','Dentition','Axial','Tissue'):
            op=u.FbxImportUI();op.automated_import_should_detect_type=False;op.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH
            op.import_as_skeletal=False;op.import_materials=False;op.import_textures=False;op.static_mesh_import_data.combine_meshes=True;op.static_mesh_import_data.auto_generate_collision=False
            ob=imp('SM_Pale_'+layer,'.fbx',op);ob.set_material(0,mat);assert E.save_loaded_asset(ob,False)
def performance():
    import math
    wren=asset('SK_LockNine_Wren');names=list(map(str,wren.get_all_morph_target_names()))
    for part,base in [('Crowd','A_VR_Resident8'),('Shelter','A_RefugeShift8'),('Exit','A_SoloThreshold8')]:
        name='A_WrenAlarm'+part;path=dst+'/'+name
        an=asset(name) if E.does_asset_exist(path) else E.duplicate_asset(dst+'/'+base,path)
        c=an.controller;c.open_bracket('She tries to keep quiet at the grille',False)
        with gzip.open(D/('WrenAlarm'+part+'.json.gz'),'rt') as src:tracks=json.load(src)
        for bone,rows in tracks.items():
            if part=='Exit' and len(rows)>1:rows=[rows[0]]*12+rows
            args=(bone,[u.Vector(*r[:3]) for r in rows],[u.Quat(*r[3:7]) for r in rows],[u.Vector(*r[7:]) for r in rows],False)
            if not c.set_bone_track_keys(*args):c.add_bone_curve(bone,False);assert c.set_bone_track_keys(*args)
        if part=='Exit':
            curves={
             'BRW_Sorrow':[(0,.32),(45,.44),(67,.52),(88,.82),(112,.75),(136,.52),(180,.41),(219,.32),(321,.36),(362,.62),(404,.57)],
             'EYE_Surprised':[(0,.19),(40,.18),(68,.34),(87,.76),(105,.68),(142,.38),(199,.25),(343,.26),(380,.65),(408,.53)],
             'MTH_A':[(0,.075),(52,.07),(69,.15),(85,.33),(105,.19),(132,.08),(202,.06),(360,.11),(384,.21),(408,.17)],
             'EYE_Close':[(0,0),(31,0),(33,.83),(36,0),(77,0),(79,.66),(82,0),(122,0),(124,.92),(128,0),(246,0),(248,.9),(251,0),(341,0),(344,.85),(347,0)]}
            for suffix,cues in curves.items():
                n=next(n for n in names if n.endswith(suffix));ident=u.AnimationCurveIdentifier();ident.set_curve_identifier(n,u.RawCurveTrackTypes.RCT_FLOAT)
                if not u.AnimationLibrary.does_curve_exist(an,n,u.RawCurveTrackTypes.RCT_FLOAT):c.add_curve(ident,4,False)
                assert c.set_curve_keys(ident,[u.RichCurveKey(time=(12+f)/24,value=v,interp_mode=u.RichCurveInterpMode.RCIM_LINEAR) for f,v in cues],False)
        c.close_bracket(False);keep_keys(an,dst);assert E.save_loaded_asset(an,False)
if __name__=='__main__':
    u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
    surfaces();performance();glass();print('EX47 SUCCESS')

