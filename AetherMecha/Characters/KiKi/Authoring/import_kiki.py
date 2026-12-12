from pathlib import Path
import sys,unreal as u
D=Path(__file__).resolve().parents[1];dest='/Game/AetherMecha/Characters/KiKi';E=u.EditorAssetLibrary;T=u.AssetToolsHelpers.get_asset_tools();M=u.MaterialEditingLibrary
ruby=D.parents[1]/'Environments/RefluxCity/TheRuby'
sys.path.insert(0,str(ruby/'SensualPrime/Authoring'))
import handoff_performance as hair
def load(path):
    a=E.load_asset(path);assert a,path;return a
def save(a):assert E.save_loaded_asset(a,False)
def imp(p,n,folder,opts=None):
    t=u.AssetImportTask();t.filename=str(p);t.destination_path=folder;t.destination_name=n;t.replace_existing=t.automated=t.save=True
    if opts:t.options=opts
    T.import_asset_tasks([t]);return load(folder+'/'+n)
def make(n,folder,cl,fac):
    return load(folder+'/'+n) if E.does_asset_exist(folder+'/'+n) else T.create_asset(n,folder,cl,fac)
u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
sk=load('/Game/AetherMecha/Characters/TheRuby/AnimeCast/VRoid/Sample3/SK_Sample3').skeleton;ui=u.FbxImportUI()
for key,val in dict(reset_to_fbx_on_material_conflict=True,automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_SKELETAL_MESH,import_as_skeletal=True,import_mesh=True,import_animations=False,import_materials=False,import_textures=False,create_physics_asset=False,skeleton=sk).items():ui.set_editor_property(key,val)
data=ui.skeletal_mesh_import_data;data.set_editor_property('reorder_material_to_fbx_order',True);data.set_editor_property('import_morph_targets',True);data.set_editor_property('normal_import_method',u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS);data.set_editor_property('threshold_position',.00001)
mesh=imp(D/'Exports/SK_KiKi.fbx','SK_KiKi',dest,ui);assert mesh.skeleton==sk
P=u.MaterialProperty
def mat(key):
    n='M_KiKi_'+key;m=make(n,dest+'/Materials',u.Material,u.MaterialFactoryNew());M.delete_all_material_expressions(m);m.set_editor_property('two_sided',True);m.set_editor_property('used_with_skeletal_mesh',True);m.set_editor_property('used_with_morph_targets',True)
    def node(cl,**props):
        n=M.create_material_expression(m,cl)
        for k,v in props.items():n.set_editor_property(k,v)
        return n
    def out(n,port,t):assert M.connect_material_property(n,port,t)
    def const(x):return node(u.MaterialExpressionConstant,r=x)
    tex=imp(D/'Textures'/(key+'.png'),'T_KiKi_'+key,dest+'/Textures')
    tex.set_editor_property('never_stream',True);save(tex)
    sample=node(u.MaterialExpressionTextureSample,texture=tex);out(sample,'RGB',P.MP_BASE_COLOR)
    if key=='Nameplate':
        tex.set_editor_property('srgb',False);save(tex);sample.set_editor_property('sampler_type',u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
        m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT);m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
        def field(code,kind,prop):
            expr=node(u.MaterialExpressionCustom);connections=[('G',sample,'RGB'),('UV',node(u.MaterialExpressionTextureCoordinate),''),('T',node(u.MaterialExpressionTime),'')]
            pins=[]
            for name,_,_ in connections:
                pin=u.CustomInput();pin.set_editor_property('input_name',name);pins.append(pin)
            expr.set_editor_property('inputs',pins);expr.set_editor_property('output_type',kind);expr.set_editor_property('code',code)
            for name,n,outpin in connections:assert M.connect_material_expressions(n,outpin,expr,name)
            out(expr,'',prop)
        field('float scanGain=.83+.17*cos(6.283*(UV.y*11.-T*.65));float sweep=pow(saturate(1.-abs(frac(UV.y*.45-T*.18)-.5)*6.),3.);return (G.r*float3(.24,2.80,3.35)+G.g*float3(.36,1.52,3.80)+G.b*float3(3.2,.032,.33))*(scanGain+.18*sweep)+float3(.013,.15,.26)*(.66+.34*scanGain);',u.CustomMaterialOutputType.CMOT_FLOAT3,P.MP_EMISSIVE_COLOR)
        field('return .16+.84*saturate(G.r+G.g+G.b);',u.CustomMaterialOutputType.CMOT_FLOAT1,P.MP_OPACITY)
        M.recompile_material(m);save(m);return m
    if key=='Ruby':
        out(const(.15),'',P.MP_ROUGHNESS);out(const(.67),'',P.MP_SPECULAR)
        edge=node(u.MaterialExpressionFresnel,exponent=3.1,base_reflect_fraction=.11)
        col=node(u.MaterialExpressionConstant3Vector,constant=u.LinearColor(1.6,.009,.058,1))
        n=node(u.MaterialExpressionMultiply);M.connect_material_expressions(col,'',n,'A');M.connect_material_expressions(edge,'',n,'B');out(n,'',P.MP_EMISSIVE_COLOR)
        M.recompile_material(m);save(m);return m
    if key in ('Brows','Liner','Lashes','EyeExtra','EyeLight','Iris','Mouth','Sclera','Skin','Arms','Face'):
        m.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED);m.set_editor_property('opacity_mask_clip_value',.29);out(sample,'A',P.MP_OPACITY_MASK)
    if key in ('Gold','Ruby','Nameplate'):out(const(.68 if key=='Gold' else .31),'',P.MP_METALLIC)
    rough={'Dress':.52,'SideSilk':.36,'Ribbon':.38,'Gold':.30,'Nameplate':.42,'Roots':.53}.get(key,.55);out(const(rough),'',P.MP_ROUGHNESS)
    if key in ('Iris','Nameplate'):
        n=node(u.MaterialExpressionMultiply,const_b=.12 if key=='Iris' else .19);assert M.connect_material_expressions(sample,'RGB',n,'A');out(n,'',P.MP_EMISSIVE_COLOR)
    M.recompile_material(m);save(m);return m
slots=list(mesh.materials)
for i,s in enumerate(slots):
    key=str(s.material_slot_name).removeprefix('KiKi_')
    # UE retains section names from the first FBX. This former lens index now draws the bare arms.
    if key=='Lens' and not any(str(v.material_slot_name)=='KiKi_Arms' for v in slots):
        key='Arms';s.material_slot_name='KiKi_Arms'
    if key=='Frame':continue
    s.material_interface=mat(key);slots[i]=s
mesh.materials=slots;save(mesh)
# Film-quality hair uses curve attributes for variation from inky roots to sapphire tips.
source='/Game/AetherMecha/Environments/RefluxCity/OpeningDream/ForestSilk/M_Lhaeira_Silk'
path=dest+'/Hair/M_KiKi_Sapphire';m=load(path) if E.does_asset_exist(path) else E.duplicate_asset(source,path)
col=M.get_material_property_input_node(m,P.MP_BASE_COLOR);col.set_editor_property('code','return lerp(float3(.002,.009,.049),float3(.016,.085,.38),smoothstep(.05,.96,S)) * lerp(.67,1.12,U);')
# A trace of blue return remains in the deep red room between light hits.
em=M.get_material_property_input_node(m,P.MP_EMISSIVE_COLOR) or M.create_material_expression(m,u.MaterialExpressionConstant3Vector)
M.get_material_property_input_node(m,P.MP_SPECULAR).r=.18
em.constant=u.LinearColor(.001,.005,.029,1.);M.connect_material_property(em,'',P.MP_EMISSIVE_COLOR);M.recompile_material(m);save(m)
hair.DEST=dest+'/Hair';hair.SOURCE=D/'Exports';g=hair.import_hair('GR_KiKi_Sapphire')
ss=list(g.hair_groups_materials);slot=ss[0] if ss else u.HairGroupsMaterial();slot.set_editor_property('material',m);g.set_editor_property('hair_groups_materials',[slot]);save(g)
cache=hair.import_hair('KiKi_AtTheRail',g)
print('KIKI VERIFIED IMPORT',mesh.get_path_name(),len(slots),len(mesh.get_all_morph_target_names()),cache.get_path_name());print('EX47 SUCCESS')
