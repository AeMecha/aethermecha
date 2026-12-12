"""Native recognition take, extensible fangs, saliva cache and performance audio."""
def install(g):
    import unreal as u,sys,json
    src,B,sk,load,save,tasks,imp=[g[k] for k in ('src','B','sk','asset','save','tools','import_asset')]
    for postfix,mat in [('Fangs','M_Stalker_Mercury'),('Drool','M_Stalker_Spit'),('Gingiva','M_Stalker_Gingiva'),('JawFilm','M_Stalker_JawAlloy')]:
        name='GC_Crimstalker_'+postfix
        opt=u.AbcImportSettings();opt.import_type=u.AlembicImportType.GEOMETRY_CACHE
        c=opt.conversion_settings;c.preset=u.AbcConversionPreset.CUSTOM;c.scale=u.Vector(1,1,1);c.rotation=u.Vector();opt.conversion_settings=c
        sam=opt.sampling_settings;sam.frame_start=0;sam.frame_end=96 if postfix=='JawFilm' else 900;sam.skip_empty=False;opt.sampling_settings=sam
        opts=opt.geometry_cache_settings;opts.flatten_tracks=True;opts.compressed_position_precision=.009
        opts.motion_vectors=u.AbcGeometryCacheMotionVectorsImport.CALCULATE_MOTION_VECTORS_DURING_IMPORT;opt.geometry_cache_settings=opts
        t=u.AssetImportTask();t.filename=str(src/(name+'.abc'));t.destination_name=name;t.destination_path=B+'/Set';t.automated=True;t.replace_existing=True;t.save=True;t.factory=u.AlembicImportFactory();t.options=opt
        tasks.import_asset_tasks([t]);ob=load(B+'/Set/'+name);assert isinstance(ob,u.GeometryCache)
        ob.set_editor_property('materials',[load(B+'/Set/'+mat)]);save(ob)
    for name in ('Air','Dread','Outline','Growl','Click','ReturnBleed','Recognition'):
        imp(src/('Hunt_'+name+'.wav'),'Audio')
    ui=u.FbxImportUI()
    for k,v in dict(automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_ANIMATION,import_as_skeletal=True,import_mesh=False,import_animations=True,import_materials=False,import_textures=False,skeleton=sk.skeleton).items():ui.set_editor_property(k,v)
    ui.anim_sequence_import_data.set_editor_property('use_default_sample_rate',False);ui.anim_sequence_import_data.set_editor_property('custom_sample_rate',24)
    take=imp(src/'A_Spyder_Recognition.fbx','Performance',ui)
    pose=u.AnimPoseExtensions.get_anim_pose_at_time(take,0,u.AnimPoseEvaluationOptions());root=u.AnimPoseExtensions.get_ref_bone_pose(pose,'Root',u.AnimPoseSpaces.LOCAL)
    con=take.controller;con.open_bracket('Spyder | recognition and attempted escape',False)
    offsets=json.loads((src/'RecognitionHipOffsets.json').read_text());xyz=[root.translation+u.Vector(*a) for a in offsets]
    con.set_bone_track_keys('Root',xyz,[root.rotation]*len(xyz),[root.scale3d]*len(xyz),False)
    articulation=json.loads((src/'RecognitionVisemes.json').read_text())
    names=list(map(str,sk.get_all_morph_target_names()))
    def animate(n,points):
        ident=u.AnimationCurveIdentifier();ident.set_curve_identifier(n,u.RawCurveTrackTypes.RCT_FLOAT)
        if not u.AnimationLibrary.does_curve_exist(take,n,u.RawCurveTrackTypes.RCT_FLOAT):con.add_curve(ident,4,False)
        con.set_curve_keys(ident,[u.RichCurveKey(time=t,value=x,interp_mode=u.RichCurveInterpMode.RCIM_LINEAR) for t,x in sorted(points.items())],False)
    for column,vowel in enumerate(articulation['targets']):
        n=next(n for n in names if n.endswith('Fcl_MTH_'+vowel))
        if n not in map(str,sk.skeleton.get_curve_meta_data_names()):sk.skeleton.add_curve_meta_data(n)
        sk.skeleton.set_curve_meta_data_morph_target(n,True)
        assert sk.skeleton.get_curve_meta_data_morph_target(n)
        animate(n,{i/articulation['fps']:row[column] for i,row in enumerate(articulation['weights'])})
    save(sk.skeleton)
    eyes={0.:0.,12.5:0.}
    for t in (1.73,4.25,7.86,9.3,11.76):eyes.update({t:0.,t+.074:.93,t+.124:.4,t+.196:0.})
    animate(next(n for n in names if n.endswith('Fcl_EYE_Close')),eyes)
    brow=next((n for n in names if n.endswith('Fcl_BRW_Sorrow')),None)
    if brow:animate(brow,{0.:.10,.76:.32,2.58:.16,3.45:.26,5.13:.21,7.96:.30,9.06:.18,11.:.09,12.5:.05})
    con.close_bracket(False);save(take)
    sys.path.insert(0,str(src.parents[1]/'SensualPrime/Authoring'));import handoff_performance as hp
    hp.SOURCE=src;hp.DEST=B+'/Performance'
    hp.import_hair('Spyder_RecognitionFollow',load(hp.DEST+'/GR_Spyder_Surveyor'),refresh=True)
    print('RECOGNITION AND FANGS IMPORTED')

