"""Install the two seated performances and the rail props into the native bar sequence's package."""
from pathlib import Path
import unreal as u,json,gzip
B='/Game/AetherMecha/Cinematics/RefluxCity/RyderBar'
S=Path(__file__).resolve().parents[1]/'Source'
E=u.EditorAssetLibrary;A=u.AssetToolsHelpers.get_asset_tools();M=u.MaterialEditingLibrary
def asset(n,cl,fac,d='Patrons'):
    p=B+'/'+d+'/'+n;return E.load_asset(p) if E.does_asset_exist(p) else A.create_asset(n,B+'/'+d,cl,fac)
def task(n,ext,options,factory=None):
    t=u.AssetImportTask();t.filename=str(S/(n+ext));t.destination_path=B+'/Patrons';t.destination_name=n
    t.replace_existing=t.save=t.automated=True;t.options=options
    if factory:t.factory=factory
    A.import_asset_tasks([t]);a=E.load_asset(t.destination_path+'/'+n);assert a,n;return a
def save(a):assert E.save_loaded_asset(a,False)
def material(n,base,rough,emissive,opacity=1.):
    m=asset('M_Rail_'+n,u.Material,u.MaterialFactoryNew());M.delete_all_material_expressions(m)
    def node(cl,**info):
        a=M.create_material_expression(m,cl)
        for k,v in info.items():a.set_editor_property(k,v)
        return a
    def to(o,n):assert M.connect_material_property(o,'',getattr(u.MaterialProperty,'MP_'+n))
    def color(v):return node(u.MaterialExpressionConstant3Vector,constant=u.LinearColor(*v,1.))
    def sc(v):return node(u.MaterialExpressionConstant,r=v)
    def custom(inputs,code,count):
        pin=[]
        for k,v in inputs:
            i=u.CustomInput();i.set_editor_property('input_name',k);pin.append(i)
        out=node(u.MaterialExpressionCustom,inputs=pin,code=code,output_type=getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+str(count)))
        for k,v in inputs:assert M.connect_material_expressions(v,'',out,k)
        return out
    if opacity<1:
        m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT);m.set_editor_property('translucency_lighting_mode',u.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
    if n=='Air':
        m.set_editor_property('two_sided',True);m.set_editor_property('used_with_geometry_cache',True);m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
        inp=[('UV',node(u.MaterialExpressionTextureCoordinate)),('T',node(u.MaterialExpressionTime))]
        code='float v=UV.y;float x=UV.x*2-1;float a=.19*sin(13*v-1.18*T)+.085*sin(32*v-2.1*T);float b=-.25*sin(9.5*v-1.40*T);float spine=exp(-pow((x-a)/.26,2.));float veil=exp(-pow((x-b)/.57,2.));float hem=smoothstep(0.,.065,v)*smoothstep(0.,.18,1.-v);return hem*(.25*spine+.085*veil)*(.81+.19*sin(v*21.-T*2.3));'
        to(custom(inp,code,1),'OPACITY');to(color(emissive),'EMISSIVE_COLOR')
    else:
        to(color(base),'BASE_COLOR');to(sc(rough),'ROUGHNESS')
        if opacity<1:
            edge=node(u.MaterialExpressionFresnel,exponent=3.1,base_reflect_fraction=.025)
            mix=node(u.MaterialExpressionLinearInterpolate,const_a=opacity,const_b=.64)
            assert M.connect_material_expressions(edge,'',mix,'Alpha');to(mix,'OPACITY')
        if n=='Ember':
            to(custom([('P',node(u.MaterialExpressionWorldPosition))],'float s=.5+.5*sin(P.x*21.+P.z*18.)*cos(P.y*22.-P.z*11.);return lerp(float3(.85,.024,.004),float3(6.5,1.2,.06),smoothstep(.21,.81,s));',3),'EMISSIVE_COLOR')
        else:to(color(emissive),'EMISSIVE_COLOR')
    M.recompile_material(m);save(m);return m
def install():
    mats={n:material(n,*v) for n,v in {
        'Cork':((.47,.18,.041),.80,(.012,.004,.0004)),'Paper':((.86,.83,.76),.81,(.33,.30,.25)),
        'Char':((.083,.064,.061),.93,(.014,.006,.004)),'Ember':((.62,.09,.008),.79,(1.,.08,.02)),
        'PintGlass':((.27,.24,.19),.075,(.016,.014,.009),.095),'Lager':((.42,.135,.012),.14,(.13,.034,.002),.77),
        'Foam':((.91,.78,.55),.65,(.12,.10,.077)),'Air':((.2,.21,.23),1.,(.57,.52,.56),.3)}.items()}
    u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
    ui=u.FbxImportUI()
    for k,v in dict(automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH,import_as_skeletal=False,import_mesh=True,import_materials=False,import_textures=False).items():ui.set_editor_property(k,v)
    for n in ('Cigarette','Ember','Pint'):
        obj=task('SM_Rail_'+n,'.fbx',ui)
        for i,slot in enumerate(obj.static_materials):obj.set_material(i,mats[str(slot.material_slot_name)])
        save(obj)
    abc=u.AbcImportSettings();abc.import_type=u.AlembicImportType.GEOMETRY_CACHE
    co=abc.conversion_settings;co.preset=u.AbcConversionPreset.CUSTOM;co.scale=u.Vector(1,1,1);co.rotation=u.Vector();abc.conversion_settings=co
    sam=abc.sampling_settings;sam.frame_start=0;sam.frame_end=340;sam.skip_empty=False;abc.sampling_settings=sam
    opts=abc.geometry_cache_settings;opts.flatten_tracks=True;opts.compressed_position_precision=.015;abc.geometry_cache_settings=opts
    smoke=task('GC_Rail_Smoke','.abc',abc,u.AlembicImportFactory());smoke.set_editor_property('materials',[mats['Air']]);save(smoke)
    for role,miner in [('Smoker','Harlan'),('Beer','Ivo')]:
        data=json.load(gzip.open(S/(role+'_Rail.json.gz'),'rt'));mesh=E.load_asset('/Game/AetherMecha/Characters/TheRuby/AnimeCast/Miners/SK_Ruby_Miner_'+miner)
        factory=u.AnimSequenceFactory();factory.target_skeleton=mesh.skeleton
        anim=asset('A_'+miner+'_AtTheRail',u.AnimSequence,factory,'Performance');c=anim.controller;c.open_bracket('Seated performance',False);c.remove_all_bone_tracks(False);c.set_frame_rate(u.FrameRate(120,1),False);c.set_number_of_frames(u.FrameNumber(120),False);c.set_frame_rate(u.FrameRate(24,1),False);c.set_number_of_frames(u.FrameNumber(data['N']-1),False)
        for bone,samples in data['tracks'].items():
            if all(rs==samples[0] for rs in samples):samples=samples[:1]
            c.add_bone_curve(bone,False);assert c.set_bone_track_keys(bone,[u.Vector(*r[:3]) for r in samples],[u.Quat(*r[3:7]) for r in samples],[u.Vector(*r[7:]) for r in samples],False)
        c.close_bracket(False);save(anim)
if __name__=='__main__':install();print('EX47 SUCCESS')
