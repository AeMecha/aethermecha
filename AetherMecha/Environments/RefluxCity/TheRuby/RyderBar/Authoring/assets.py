from pathlib import Path
import json,gzip,unreal as u
S=Path(__file__).resolve().parents[1]/'Source';B='/Game/AetherMecha/Cinematics/RefluxCity/RyderBar'
E=u.EditorAssetLibrary;T=u.AssetToolsHelpers.get_asset_tools();L=u.MaterialEditingLibrary
def load(path):
    a=E.load_asset(path);assert a,path;return a
def make(name,d,kind,factory):
    path=B+'/'+d+'/'+name
    return load(path) if E.does_asset_exist(path) else T.create_asset(name,B+'/'+d,kind,factory)
def imp(p,n,d,opts=None):
    task=u.AssetImportTask();task.filename=str(p);task.destination_path=B+'/'+d;task.destination_name=n;task.replace_existing=task.automated=task.save=True
    if opts:task.options=opts
    T.import_asset_tasks([task]);return load(B+'/'+d+'/'+n)
def save(o):assert E.save_loaded_asset(o,False)
P=u.MaterialProperty
def material(name,base,emit,opacity,rough):
    m=make('M_Azure_'+name,'Glass',u.Material,u.MaterialFactoryNew());L.delete_all_material_expressions(m)
    def node(cl,**props):
        n=L.create_material_expression(m,cl)
        for k,v in props.items():n.set_editor_property(k,v)
        return n
    def out(n,p):assert L.connect_material_property(n,'',p)
    def color(v):return node(u.MaterialExpressionConstant3Vector,constant=u.LinearColor(*v,1))
    def scalar(v):return node(u.MaterialExpressionConstant,r=v)
    if opacity<1:
        m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT);m.set_editor_property('translucency_lighting_mode',u.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
        edge=node(u.MaterialExpressionFresnel,exponent=3.1,base_reflect_fraction=.045)
        interp=node(u.MaterialExpressionLinearInterpolate,const_a=opacity,const_b=min(.92,opacity+.52))
        assert L.connect_material_expressions(edge,'',interp,'Alpha');out(interp,P.MP_OPACITY)
    out(color(base),P.MP_BASE_COLOR);out(scalar(rough),P.MP_ROUGHNESS);out(scalar(.64),P.MP_SPECULAR)
    if name in ('Foil','Stopper'):out(scalar(.81),P.MP_METALLIC)
    if name=='Azure':
        pos=node(u.MaterialExpressionWorldPosition);clock=node(u.MaterialExpressionTime)
        ins=[]
        for k in ['W','T']:
            i=u.CustomInput();i.set_editor_property('input_name',k);ins.append(i)
        fog=node(u.MaterialExpressionCustom,inputs=ins,output_type=u.CustomMaterialOutputType.CMOT_FLOAT3,
            code='float n=0.5+0.5*sin(W.z*1.2+2.1*sin(W.y*.72+W.x*.4+.42*T)+1.15*cos(W.z*.6-.22*T)); return lerp(float3(.003,.10,.59),float3(.017,.23,.91),smoothstep(.12,.97,n));')
        assert L.connect_material_expressions(pos,'',fog,'W') and L.connect_material_expressions(clock,'',fog,'T');out(fog,P.MP_EMISSIVE_COLOR)
    else:out(color(emit),P.MP_EMISSIVE_COLOR)
    L.recompile_material(m);save(m);return m
mats={k:material(k,*v) for k,v in {'Bottle':((.016,.044,.051),(.0008,.002,.003),1.,.22),'Foil':((.44,.25,.095),(0,0,0),1.,.31),'Stopper':((.33,.39,.42),(0,0,0),1.,.23),'Crystal':((.13,.29,.48),(.001,.008,.023),.075,.095),'Azure':((.008,.15,.48),(0,0,0),1.,.16),'Ice':((.15,.33,.55),(.033,.16,.28),.61,.15),'Bubbles':((.50,.82,.93),(.13,.45,.81),1,.2)}.items()}
u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0');ui=u.FbxImportUI()
for k,v in dict(automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH,import_as_skeletal=False,import_mesh=True,import_materials=False,import_textures=False).items():ui.set_editor_property(k,v)
for asset in ['SM_AzureCloud','SM_Azure_Tumbler','SM_Azure_Cordial','SM_Azure_Ice','SM_Azure_Decanter','SM_Azure_Pour']:
    o=imp(S/(asset+'.fbx'),asset,'Glass',ui)
    for j,slot in enumerate(o.static_materials):o.set_material(j,mats[str(slot.material_slot_name)])
    save(o)
jet=material('Jet',(.015,.11,.24),(.006,.09,.24),.40,.105)
jet.set_editor_property('used_with_geometry_cache',True);jet.set_editor_property('two_sided',True)
# Keep one grazing highlight running along the stream; the core stays optically thinner.
flow_node=L.create_material_expression(jet,u.MaterialExpressionCustom)
inputs=[('Nrm',u.MaterialExpressionPixelNormalWS),('View',u.MaterialExpressionCameraVectorWS),('Pos',u.MaterialExpressionWorldPosition),('Clock',u.MaterialExpressionTime)]
pins=[]
for nm,_ in inputs:
    pin=u.CustomInput();pin.set_editor_property('input_name',nm);pins.append(pin)
flow_node.set_editor_property('inputs',pins);flow_node.set_editor_property('output_type',u.CustomMaterialOutputType.CMOT_FLOAT3)
flow_node.set_editor_property('code','float3 n=normalize(Nrm);float rim=pow(1-abs(dot(n,normalize(View))),2.4);float glint=pow(saturate(dot(reflect(-normalize(View),n),normalize(float3(.54,-.69,.48)))),18);float streak=.84+.16*sin(Pos.z*1.9+Clock*24.+.5*sin(Pos.z+Clock*15.));return float3(.013,.14,.37)*streak+rim*float3(.07,.25,.48)+glint*float3(.63,.71,.82);')
for nm,cl in inputs:L.connect_material_expressions(L.create_material_expression(jet,cl),'',flow_node,nm)
L.connect_material_property(flow_node,'',P.MP_EMISSIVE_COLOR);L.recompile_material(jet);save(jet)
mats['Azure'].set_editor_property('used_with_geometry_cache',True);L.recompile_material(mats['Azure']);save(mats['Azure'])
abc=u.AbcImportSettings();abc.import_type=u.AlembicImportType.GEOMETRY_CACHE
co=abc.conversion_settings;co.preset=u.AbcConversionPreset.CUSTOM;co.scale=u.Vector(1,1,1);co.rotation=u.Vector();abc.conversion_settings=co
samples=abc.sampling_settings;samples.frame_start=0;samples.frame_end=78;samples.skip_empty=False;abc.sampling_settings=samples
options=abc.geometry_cache_settings;options.flatten_tracks=True;options.compressed_position_precision=.006;abc.geometry_cache_settings=options
for name,surface in [('GC_Azure_CordialFlight',jet),('GC_Azure_Filling',mats['Azure'])]:
    task=u.AssetImportTask();task.filename=str(S/(name+'.abc'));task.destination_path=B+'/Glass';task.destination_name=name;task.replace_existing=task.automated=task.save=True;task.factory=u.AlembicImportFactory();task.options=abc
    T.import_asset_tasks([task]);stream_asset=load(B+'/Glass/'+name);stream_asset.set_editor_property('materials',[surface]);save(stream_asset)
for k in ('Ryder_AtTheBar','KiKi_Reply','Cordial_over_ice','Glass_on_rail','Ice_on_brass'):
    wave=imp(S/(k+'.wav'),'SW_'+k,'Audio');wave.set_editor_property('loading_behavior',u.SoundWaveLoadingBehavior.FORCE_INLINE);wave.set_sound_asset_compression_type(u.SoundAssetCompressionType.PCM);save(wave)
skins={'Ryder':'/Game/AetherMecha/Characters/Ryder/SK_Ryder','Bartender':'/Game/AetherMecha/Characters/KiKi/SK_KiKi'}
for role,path in skins.items():
    sk=load(path);d=json.load(gzip.open(S/(role+'.json.gz'),'rt'));fac=u.AnimSequenceFactory();fac.target_skeleton=sk.skeleton
    a=make('A_'+role+'_AzureCloud','Performance',u.AnimSequence,fac);c=a.controller
    c.open_bracket('At the Ruby bar',False);c.remove_all_bone_tracks(False)
    c.set_frame_rate(u.FrameRate(120,1),False);c.set_number_of_frames(u.FrameNumber(120),False);c.set_frame_rate(u.FrameRate(24,1),False);c.set_number_of_frames(u.FrameNumber(d['N']-1),False)
    for n,rs in d['tracks'].items():
        c.add_bone_curve(n,False);assert c.set_bone_track_keys(n,[u.Vector(*r[:3]) for r in rs],[u.Quat(*r[3:7]) for r in rs],[u.Vector(*r[7:10]) for r in rs],False),n
    done=[]
    for suff,(times,vs) in d['face'].items():
        name=next((k for k in sk.get_all_morph_target_names() if str(k).endswith(suff)),None)
        if not name:continue
        sk.skeleton.add_curve_meta_data(name);sk.skeleton.set_curve_meta_data_morph_target(name,True)
        ident=u.AnimationCurveIdentifier();ident.set_curve_identifier(name,u.RawCurveTrackTypes.RCT_FLOAT)
        if not u.AnimationLibrary.does_curve_exist(a,name,u.RawCurveTrackTypes.RCT_FLOAT):c.add_curve(ident,4,False)
        c.set_curve_keys(ident,[u.RichCurveKey(time=t,value=v,interp_mode=u.RichCurveInterpMode.RCIM_LINEAR) for t,v in zip(times,vs)],False);done.append(str(name))
    c.close_bracket(False);save(a);save(sk.skeleton);print('BAR PERFORMANCE',role,done)
    assert len(done)>=7
print('EX47 SUCCESS')
