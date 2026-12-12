"""Lock Nine's optional bioluminescence. Cache vertices carry their rest coordinates through each pose."""
import json
import hashlib
import collections
from pathlib import Path
import unreal as u
import relief_visual_refinements as r

ROOT=Path(__file__).resolve().parents[1]/'Source/Relief/Veins'
FOLDER=r.FOLDER+'/Vessels'
E=r.E;M=u.MaterialEditingLibrary
FIELD="""
float3 p=P-.5;
float seed=Phase;
float z=p.z;
float bend=.156*sin(10.6*z+4.*p.y+seed)+.071*sin(24.*z-3.8*p.x+2.*seed)+.024*sin(53.*z+5.*p.y);
float twist=4.7*p.x+2.3*p.y+1.22*sin(4.1*p.y-1.8*z+seed)+bend+.09*sin(8.*p.x-13.*p.y);
float cell=floor(twist+.5);float trunk=twist-cell;
float spacing=.037+.009*sin(z*19.+cell);
float aa=clamp(fwidth(trunk),.004,.095);
float main=1.-smoothstep(spacing-aa*.42,spacing+aa*.61,abs(trunk));
float mainHalo=exp(-abs(trunk)*19.);
float off=frac(z*3.65+cell*.386+.2*sin(5.6*p.y)+seed*.19);
float grow=smoothstep(.09,.94,off);
float side=sin(2.7*cell+floor(z*3.65+cell*.386+.2*sin(5.6*p.y)+seed*.19)*16.3+seed)>.0?1.:-1.;
float bud=trunk-side*(.39*grow+.034*sin(14.*off+3.*cell)*grow);
float taper=.026*(1.-.83*grow);
float cap= (1.-smoothstep(.79,.98,off))*smoothstep(.04,.16,off);
float twig=(1.-smoothstep(max(.001,taper-.32*aa),taper+.65*aa,abs(bud)))*cap;
float small=bud+side*(.061+.19*smoothstep(.48,.86,off)+.012*sin(29.*off));
float hair=(1.-smoothstep(.006,.012+.45*aa,abs(small)))*smoothstep(.39,.54,off)*(1.-smoothstep(.76,.91,off));
float pulse=.76+.24*pow(.5+.5*cos(3.8*T-10.*z+seed+cell*.9),4.);
float broken=.56+.44*smoothstep(-.74,.47,sin(p.y*8.+p.z*10.+seed)+.43*cos(17.*p.x-11.*p.y));
return float3(max(main,max(.73*twig,.37*hair))*pulse*broken,mainHalo*broken,max(main,.75*twig));
"""
def spec(mat):
    n=mat.get_name()
    if n in ('M_Pursuit_Hide','M_Pursuit_Marrow','M_Rail_PaleHide','M_Rail_PaleMarrow'):return .65 if 'Marrow' in n else 1.
    if n in ('M_Stalker_Plate','M_Stalker_Suture','M_Stalker_Cable'):return .44 if 'Cable' in n else .68
    if n.startswith(('M_Rail_Pale','M_Rail_Revenant','M_Rail_Window')):
        for part,m in [('Dermis',1.),('Tissue',.95),('Axial',.47),('Cranium',.58),('Mandible',.56),('Portrait',.62),('Gum',.54),('Bionics',.38)]:
            if n.endswith(part):return m
    return 0.

def import_fields():
    E.make_directory(FOLDER)
    manifest=json.loads((ROOT/'Sources.json').read_text())
    for name,(original,f0,f1,filename,_) in manifest.items():
        path=FOLDER+'/'+name+'_Vessels'
        if E.does_asset_exist(path):continue
        src=r.asset(original)
        op=u.AbcImportSettings();op.import_type=u.AlembicImportType.GEOMETRY_CACHE
        cv=op.conversion_settings;cv.preset=u.AbcConversionPreset.CUSTOM;cv.scale=r.V(1,1,1);cv.rotation=r.V();op.conversion_settings=cv
        sm=op.sampling_settings;sm.frame_start=f0;sm.frame_end=f1;sm.skip_empty=False;op.sampling_settings=sm
        opts=op.geometry_cache_settings;opts.flatten_tracks=True
        opts.compressed_position_precision=.02 if 'Revenant' in name else .05
        opts.motion_vectors=u.AbcGeometryCacheMotionVectorsImport.CALCULATE_MOTION_VECTORS_DURING_IMPORT
        op.geometry_cache_settings=opts
        task=u.AssetImportTask();task.filename=str(ROOT/(name+'_Vessels.abc'));task.destination_name=name+'_Vessels'
        task.destination_path=FOLDER;task.options=op;task.factory=u.AlembicImportFactory();task.automated=True;task.save=True
        r.T.import_asset_tasks([task])
        asset=r.asset(path);asset.set_editor_property('materials',list(src.materials))
        assert (asset.start_frame,asset.end_frame)==(src.start_frame,src.end_frame),(name,asset.end_frame,src.end_frame)
        assert E.save_loaded_asset(asset,False)
    print('VESSEL IMPORT',len(manifest))

def mesh_performances(master):
    # Keep an exact independent baseline. The new takes use the same timing, mesh topology and original surface.
    lookup=json.loads((ROOT/'Sources.json').read_text())
    shots=master.find_tracks_by_type(u.MovieSceneCinematicShotTrack)[0].get_sections()
    originals={}
    for s in shots:
        cur=s.get_sequence();name=cur.get_name().split('_RestPositions',1)[0]
        originals[name]=r.asset(r.EDIT+'/'+name)
    for name,src in originals.items():
        path=FOLDER+'/'+name+'_RestPositions'
        disk=Path(u.Paths.project_content_dir())/(src.get_path_name().split('.')[0].removeprefix('/Game/')+'.uasset')
        revision=hashlib.sha256(disk.read_bytes()).hexdigest()
        if E.does_asset_exist(path):
            prior_revision=E.get_metadata_tag(r.asset(path),'SourcePerformanceSHA256')
            if prior_revision and prior_revision!=revision:path+='_'+revision[:12]
        dst=r.asset(path) if E.does_asset_exist(path) else E.duplicate_asset(r.EDIT+'/'+name,path)
        E.set_metadata_tag(dst,'SourcePerformanceSHA256',revision)
        count=0
        for b in dst.get_possessables():
            for tr in b.find_tracks_by_type(u.MovieSceneGeometryCacheTrack):
                for s in tr.get_sections():
                    p=s.params
                    if p.geometry_cache_asset:
                        n=p.geometry_cache_asset.get_name()
                        if n in lookup:
                            p.geometry_cache_asset=r.asset(FOLDER+'/'+n+'_Vessels');s.params=p;count+=1
        for s in shots:
            if s.get_sequence().get_name().split('_RestPositions',1)[0]==name:s.set_sequence(dst)
        assert E.save_loaded_asset(dst,False)
        print('VESSEL PERFORMANCE',name,count)

def optical_variant(original,static):
    name=original.get_name()+('_Rigid' if static else '_Cache')+'Veins'
    path=FOLDER+'/'+name
    mat=r.asset(path) if E.does_asset_exist(path) else E.duplicate_asset(original.get_path_name().split('.')[0],path)
    previous=M.get_material_property_input_node(mat,u.MaterialProperty.MP_EMISSIVE_COLOR)
    if previous and str(previous.get_editor_property('desc'))=='Nanobot vessels plus original light':return mat
    def node(cls,**props):
        ob=M.create_material_expression(mat,cls)
        for k,value in props.items():ob.set_editor_property(k,value)
        return ob
    def wire(a,slot,b,out=''):
        assert M.connect_material_expressions(a,out,b,slot)
    def const(v):return node(u.MaterialExpressionConstant,r=v)
    def custom(code,pins,count):
        inp=[]
        for n in pins:
            p=u.CustomInput();p.set_editor_property('input_name',n);inp.append(p)
        obj=node(u.MaterialExpressionCustom,code=code,inputs=inp,output_type=getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+str(count)))
        for n,x in pins.items():wire(x,n,obj)
        return obj
    pre=node(u.MaterialExpressionPreSkinnedPosition)
    interp=node(u.MaterialExpressionVertexInterpolator);wire(pre,'',interp)
    # Static head meshes are modelled in head-local cm. A fallback covers brief background poses without rest colors.
    field=custom('return Q/'+('28.' if static else '143.')+'+.5;',{'Q':interp},3)
    if not static:
        field=custom('return min(min(C.r,C.g),C.b)>.998?Q:C.rgb;',{'C':node(u.MaterialExpressionVertexColor),'Q':field},3)
    clock=node(u.MaterialExpressionCollectionParameter,collection=r.asset(r.D+'MPC_LockNineAtmosphere'),parameter_name='FilmSeconds')
    phase=node(u.MaterialExpressionScalarParameter,parameter_name='IndividualPulse',use_custom_primitive_data=True,primitive_data_index=16)
    vessel=custom(FIELD,{'P':field,'Phase':phase,'T':clock},3)
    power=spec(original)*(1.0 if static else 1.18)
    if 'Window' in name:power*=.72
    em=custom('return G*(V.x*float3(1.34,.19,.012)+V.y*float3(.132,.010,.001));',{'V':vessel,'G':const(power)},3)
    add=node(u.MaterialExpressionAdd);add.set_editor_property('desc','Nanobot vessels plus original light')
    if previous:wire(previous,'A',add)
    else:wire(const(0.),'A',add)
    wire(em,'B',add);assert M.connect_material_property(add,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
    base=M.get_material_property_input_node(mat,u.MaterialProperty.MP_BASE_COLOR)
    if base:
        mixed=custom('return lerp(B.rgb,B.rgb*.38+float3(.081,.005,.003),saturate(.66*V.y+.37*V.z));',{'B':base,'V':vessel},3)
        assert M.connect_material_property(mixed,'',u.MaterialProperty.MP_BASE_COLOR)
    if not static:M.set_material_usage(mat,u.MaterialUsage.MATUSAGE_GEOMETRY_CACHE)
    M.recompile_material(mat);assert E.save_loaded_asset(mat,False)
    return mat

def install_layer():
    import zlib
    variant={}
    counts=collections.Counter()
    for ob in r.A.get_all_level_actors():
        gc=isinstance(ob,u.GeometryCacheActor)
        if not gc and not isinstance(ob,u.StaticMeshActor):continue
        c=ob.get_geometry_cache_component() if gc else ob.static_mesh_component
        label=ob.get_actor_label()
        slots=[]
        for i in range(c.get_num_materials()):
            mat=c.get_material(i)
            if mat and spec(mat):slots.append((i,mat))
        if not slots:continue
        for i,mat in slots:
            k=(mat.get_path_name(),not gc)
            if k not in variant:variant[k]=optical_variant(mat,not gc)
            b=r.child(ob,c)
            tr=b.add_track(u.MovieScenePrimitiveMaterialTrack)
            info=u.ComponentMaterialInfo();info.material_type=u.ComponentMaterialType.INDEXED_MATERIAL
            info.material_slot_index=i
            slot_names=c.get_material_slot_names()
            if len(slot_names)>i:info.material_slot_name=slot_names[i]
            tr.set_material_info(info)
            # The grille portrait replaces this earlier head. Honour its authored material hide.
            from relief_standalone_edit import picture_frame
            end=picture_frame(1078) if label=='Inspection bay | cranium' else r.FRAMES
            sec=r.section(tr,(0,end));sec.get_all_channels()[0].add_key(u.FrameNumber(0),variant[k])
            counts[mat.get_name()]+=1
        group=label.rsplit('|',1)[0]
        phase=(zlib.crc32(group.encode('utf-8'))%3709)/3709*5.5
        c.modify();c.set_default_custom_primitive_data_float(16,phase)
    assert counts['M_Pursuit_Hide']>=100 and counts['M_Rail_WindowPortrait']>=1 and counts['M_Rail_RevenantDermis']>=5,counts
    print('VESSEL COVERAGE',sum(counts.values()),dict(counts))
    from relief_revenant_heartbeat import install as install_heartbeat
    install_heartbeat(r.seq)
    from relief_vessel_roots import install as install_roots
    install_roots(r.seq)

def upgrade():
    l=u.get_editor_subsystem(u.LevelEditorSubsystem);assert l.load_level(r.B+'/L_Reflux_PumpExchange')
    master=r.asset(r.EDIT+'/LS_LockNine_Standalone')
    import_fields();mesh_performances(master)
    s=r.begin('Vessels');install_layer();assert E.save_loaded_asset(s,False)
    r.attach(master);assert E.save_loaded_asset(master,False);assert l.save_current_level()
    print('LOCK CHECK OK')

