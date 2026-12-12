"""Prepare material alternatives on placed actors in the portrait review level."""
from pathlib import Path
import unreal as u

B='/Game/AetherMecha/Environments/RefluxCity/OpeningDream'
F=B+'/PortraitReview'; M=F+'/Materials'; T=F+'/Textures'
SOURCE=Path('/mnt/MECHA/AetherMecha/Environments/RefluxCity/OpeningDream/Source/PortraitReview')
E=u.EditorAssetLibrary; L=u.MaterialEditingLibrary; P=u.MaterialProperty
tools=u.AssetToolsHelpers.get_asset_tools()
levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
for folder in (M,T):E.make_directory(folder)
MAP=F+'/L_PortraitReview'
if not E.does_asset_exist(MAP):
    assert levels.load_level(B+'/L_OpeningDream')
    world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
    assert u.EditorLoadingAndSavingUtils.save_map(world,MAP)
assert levels.load_level(MAP)
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
assert world.get_outermost().get_name()==MAP,world.get_path_name()
actors={a.get_actor_label():a for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()}

def save(asset):
    assert E.save_loaded_asset(asset,False),asset.get_path_name()

def load_texture(name,normal):
    path=T+'/'+name
    if not E.does_asset_exist(path):
        task=u.AssetImportTask();task.filename=str(SOURCE/(name+'.png'));task.destination_path=T
        task.automated=True;task.save=True;tools.import_asset_tasks([task])
    tex=u.load_asset(path);assert tex,path
    tex.set_editor_property('srgb',False)
    tex.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_NORMALMAP if normal else u.TextureCompressionSettings.TC_MASKS)
    save(tex);return tex

def make_profile(who):
    name='SSP_'+who+'_Portrait';path=M+'/'+name
    asset=u.load_asset(path) if E.does_asset_exist(path) else tools.create_asset(name,M,u.SubsurfaceProfile,u.SubsurfaceProfileFactory())
    s=asset.get_editor_property('settings');is_jay=who=='Jay'
    for key,val in dict(enable_burley=True,enable_mean_free_path=True,world_unit_scale=.1,
            surface_albedo=u.LinearColor(*((.66,.34,.21,1) if is_jay else (.69,.44,.43,1))),
            mean_free_path_color=u.LinearColor(1.,.38,.23,1.),mean_free_path_distance=1.75 if is_jay else 1.55,
            roughness0=.72,roughness1=1.38,lobe_mix=.68,
            transmission_tint_color=u.LinearColor(1,.56,.43,1)).items():s.set_editor_property(key,val)
    asset.set_editor_property('settings',s);save(asset)
    return asset

def node(m,kind,x=0,y=0):
    return L.create_material_expression(m,kind,x,y)
def scalar(m,v):
    obj=node(m,u.MaterialExpressionConstant);obj.r=v;return obj
def pin(n,out,target,name):
    assert L.connect_material_expressions(n,out,target,name),(n.get_name(),target.get_name(),name)
def output(m,p,n,out=''):
    assert L.connect_material_property(n,out,p),(m.get_name(),p)
def prop(m,p):
    n=L.get_material_property_input_node(m,p)
    return (n,L.get_material_property_input_node_output_name(m,p)) if n else None
def custom(m,title,code,inputs,size=1):
    n=node(m,u.MaterialExpressionCustom);n.set_editor_property('desc',title)
    n.set_editor_property('output_type',getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+str(size)))
    ports=[]
    for name in inputs:
        port=u.CustomInput();port.set_editor_property('input_name',name);ports.append(port)
    n.set_editor_property('inputs',ports);n.set_editor_property('code',code)
    for name,(other,chan) in inputs.items():pin(other,chan,n,name)
    return n
def sample(m,tex,normal=False):
    n=node(m,u.MaterialExpressionTextureSample);n.texture=tex
    n.set_editor_property('sampler_type',u.MaterialSamplerType.SAMPLERTYPE_NORMAL if normal else u.MaterialSamplerType.SAMPLERTYPE_MASKS)
    return n
def dupe(source,path):
    return u.load_asset(path) if E.does_asset_exist(path) else E.duplicate_asset(source.get_path_name().split('.')[0],path)
def duplicate_chain(active,who,slot):
    chain=[];parent=active
    while isinstance(parent,u.MaterialInstanceConstant):chain.append(parent);parent=parent.parent
    stem=who+'_'+slot
    master=dupe(parent,M+'/M_'+stem);new_parent=master
    for depth,src in enumerate(reversed(chain)):
        inst=dupe(src,M+'/MI_'+stem+('_Base'+str(depth) if depth+1<len(chain) else ''))
        L.set_material_instance_parent(inst,new_parent)
        overrides=inst.get_editor_property('base_property_overrides')
        overrides.set_editor_property('override_shading_model',False)
        inst.set_editor_property('base_property_overrides',overrides)
        inst.set_editor_property('override_subsurface_profile',False)
        L.update_material_instance(inst);save(inst);new_parent=inst
    return master,new_parent

def skin(m,who,face,profile,packed,normal):
    m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_SUBSURFACE_PROFILE)
    m.set_editor_property('subsurface_profile',profile)
    if face:
        response=sample(m,packed);detail=sample(m,normal,True)
        base=prop(m,P.MP_BASE_COLOR)
        n=custom(m,'Capillary colour at ears and cheekbones','return Skin*lerp(float3(1,1,1),float3(1.04,0.89,0.85),Blood);',{'Skin':base,'Blood':(response,'B')},3)
        output(m,P.MP_BASE_COLOR,n)
        prev=prop(m,P.MP_NORMAL)
        if prev:
            n=custom(m,'Combine existing facial relief with fine skin detail','return normalize(float3(N0.xy+N1.xy, max(.1,N0.z*N1.z)));',{'N0':prev,'N1':(detail,'RGB')},3)
        else:n=detail
        output(m,P.MP_NORMAL,n)
        output(m,P.MP_ROUGHNESS,response,'R');output(m,P.MP_OPACITY,response,'G')
    else:
        output(m,P.MP_ROUGHNESS,scalar(m,.49));output(m,P.MP_OPACITY,scalar(m,.64))
    output(m,P.MP_SPECULAR,scalar(m,.33 if who=='Jay' else .37))

ellipse='float2 q=float2((frac(UV.x*2)-.5)/.233,(UV.y-.5)/.260); '
def cap(m,uv):
    normal=node(m,u.MaterialExpressionVertexNormalWS)
    return custom(m,'Fitted corneal cap in centimetres',ellipse+'float r=saturate(1-dot(q,q));return N*(.048*r*r);',{'UV':(uv,''),'N':(normal,'')},3)

def eye(m,who,slot):
    uv=node(m,u.MaterialExpressionTextureCoordinate)
    if slot=='Highlight':
        output(m,P.MP_WORLD_POSITION_OFFSET,cap(m,uv));return
    m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_EYE)
    iris=slot=='Iris'
    if iris:
        view=node(m,u.MaterialExpressionCameraVectorWS)
        offset=custom(m,'Refraction through the corneal dome',ellipse+'''float r=saturate(1-dot(q,q));
float3 v=TransformWorldVectorToTangent(Parameters.TangentToWorld,V);
return UV+float2(.008,.016)*clamp(v.xy/max(.65,v.z),-1.25,1.25)*r;''',{'UV':(uv,''),'V':(view,'')},2)
        for tex in list(u.ObjectIterator(u.MaterialExpressionTextureSample)):
            if tex.get_outer()==m and tex.texture and ('Iris' in tex.texture.get_name() or (isinstance(tex,u.MaterialExpressionTextureSampleParameter) and str(tex.get_editor_property('parameter_name'))=='Surface')):
                pin(offset,'',tex,str(L.get_material_expression_input_names(tex)[0]))
        outnormal=custom(m,'Corneal optical normal',ellipse+'float r=length(q);float2 slope=q*.36*(1-smoothstep(.72,1.18,r));return normalize(float3(slope,1));',{'UV':(uv,'')},3)
        output(m,P.MP_NORMAL,outnormal)
        output(m,P.MP_WORLD_POSITION_OFFSET,cap(m,uv))
        color=prop(m,P.MP_BASE_COLOR)
        tone=custom(m,'Iris fibres and limbal ring',ellipse+'''float r=length(q);float a=atan2(q.y,q.x);
float rings=smoothstep(.28,.42,r)*(1-smoothstep(.85,1.,r));
float fibres=sin(97*a+4*sin(13*a)+r*5)*.065+sin(53*a-r*12)*.045;
return C*(1+fibres*rings)*(1-.25*smoothstep(.77,.98,r));''',{'UV':(uv,''),'C':color},3)
        output(m,P.MP_BASE_COLOR,tone)
        if who=='Lhaeira':
            emission=prop(m,P.MP_EMISSIVE_COLOR)
            glow=custom(m,'Keep the crimson luminous beneath the cornea',ellipse+'''float r=length(q);float a=atan2(q.y,q.x);
return E*(.35+.51*smoothstep(.19,.40,r))*(1-.65*smoothstep(.75,1.,r))*(1+.065*sin(a*64+r*8));''',{'E':emission,'UV':(uv,'')},3)
            output(m,P.MP_EMISSIVE_COLOR,glow)
    output(m,P.MP_ROUGHNESS,scalar(m,.14 if iris else .26));output(m,P.MP_SPECULAR,scalar(m,.46))
    attrs=node(m,u.MaterialExpressionMakeMaterialAttributes)
    names={str(n).replace(' ','').lower():str(n) for n in L.get_material_expression_input_names(attrs)}
    def plug(key,inp):
        if inp:pin(*inp,attrs,names[key])
    for key,p in [('basecolor',P.MP_BASE_COLOR),('normal',P.MP_NORMAL),('roughness',P.MP_ROUGHNESS),('specular',P.MP_SPECULAR),('emissivecolor',P.MP_EMISSIVE_COLOR),('opacitymask',P.MP_OPACITY_MASK),('worldpositionoffset',P.MP_WORLD_POSITION_OFFSET)]:
        plug(key,prop(m,p))
    # MakeMaterialAttributes labels its generic custom data pins ClearCoat and
    # ClearCoatRoughness. Eye consumes those same channels as iris mask and depth.
    mask=custom(m,'Optical iris boundary',ellipse+'return 1-smoothstep(.86,1.02,length(q));',{'UV':(uv,'')}) if iris else scalar(m,0)
    plug('clearcoat',(mask,''));plug('clearcoatroughness',(scalar(m,.27 if iris else 0),''))
    m.set_editor_property('use_material_attributes',True);output(m,P.MP_MATERIAL_ATTRIBUTES,attrs)

for who,label in [('Jay','Jay | before Reflux'),('Lhaeira','Surface vision | Lhaeira')]:
    profile=make_profile(who);packed=load_texture('T_'+who+'_SkinResponse',False);normal=load_texture('T_'+who+'_SkinMicro_N',True)
    c=actors[label].skeletal_mesh_component
    for actual in c.get_material_slot_names():
        name=str(actual).split('_')[-1]
        slot='Highlight' if name in ('Catchlight','EyeLight') else name
        if slot not in ('Face','Skin','Body','Iris','Sclera','Highlight'):continue
        idx=c.get_material_index(actual);active=c.get_material(idx)
        # Retrieve the approved source names even when the review level is restaged.
        masterpath=M+'/M_'+who+'_'+slot
        if E.does_asset_exist(masterpath) and active.get_path_name().startswith(M+'/MI_'):
            print('ALREADY STAGED',who,slot);continue
        mat,mi=duplicate_chain(active,who,slot)
        if slot in ('Face','Skin','Body'):skin(mat,who,slot=='Face',profile,packed,normal)
        else:eye(mat,who,slot)
        L.recompile_material(mat);save(mat)
        L.update_material_instance(mi);save(mi)
        c.set_material(idx,mi)
        print('PORTRAIT SLOT',who,slot,mat.get_editor_property('shading_model'),mi.get_path_name())
assert levels.save_current_level()
print('PORTRAIT STAGE COMPLETE')
