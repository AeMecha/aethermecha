"""Import the dedicated shoreline assets and the two performances, and compile the coast shaders."""
from pathlib import Path
import unreal as u, math, os
src=Path(__file__).resolve().parents[1]/'Source'
author=src.parent/'Authoring'
B='/Game/AetherMecha/Environments/BeachNight'
E=u.EditorAssetLibrary; L=u.MaterialEditingLibrary; tools=u.AssetToolsHelpers.get_asset_tools()
def asset(n,folder,cls,factory):
    p=B+'/'+folder+'/'+n
    return E.load_asset(p) if E.does_asset_exist(p) else tools.create_asset(n,B+'/'+folder,cls,factory())
def imp(n,folder,ext,opt=None):
    p=B+'/'+folder+'/'+n
    rebuild = os.getenv('BEACH_REIMPORT','')
    if E.does_asset_exist(p) and rebuild!='1' and n not in rebuild.split(','): return E.load_asset(p)
    t=u.AssetImportTask();t.filename=str(src/(n+ext));t.destination_path=B+'/'+folder;t.destination_name=n;t.automated=True;t.replace_existing=True;t.save=True
    if opt:t.options=opt
    tools.import_asset_tasks([t])
    assert E.does_asset_exist(p),(p,t.imported_object_paths)
    return E.load_asset(p)
for folder in ['Meshes','Materials','Performances','Audio','Edit']:
    E.make_directory(B+'/'+folder)
import sys
sys.path.insert(0,str(author))
from brush_layout import plants
brush_meshes=['SM_'+plant for plant in plants]
u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
for n in ['SM_TidalStrand','SM_SeaOats','SM_ShellFragments','SM_SaltScrub','SM_Spindrift','SM_WrackAndCockles','SM_SwashShells'] + brush_meshes:
    ui=u.FbxImportUI()
    for k,v in dict(automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH,import_mesh=True,import_as_skeletal=False,import_materials=False,import_textures=False).items():ui.set_editor_property(k,v)
    d=ui.static_mesh_import_data;d.set_editor_property('generate_lightmap_u_vs',False);d.set_editor_property('auto_generate_collision',False);d.set_editor_property('normal_import_method',u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
    if n in brush_meshes:
        d.set_editor_property('vertex_color_import_option',u.VertexColorImportOption.REPLACE)
        d.set_editor_property('static_mesh_lod_group','SmallProp')
    m=imp(n,'Meshes','.fbx',ui);print('MESH_BOUNDS',n,m.get_bounding_box())
for who,base in [('Jay','Jay/PreAetherMecha/SK_Jay_Pre_AetherMecha'),('Neoma','Neoma/SK_Neoma')]:
    mesh=E.load_asset('/Game/AetherMecha/Characters/'+base);sk=mesh.skeleton
    ui=u.FbxImportUI()
    for k,v in dict(automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_ANIMATION,import_mesh=False,import_animations=True,import_as_skeletal=True,import_materials=False,import_textures=False,skeleton=sk).items():ui.set_editor_property(k,v)
    ui.anim_sequence_import_data.set_editor_property('use_default_sample_rate',False);ui.anim_sequence_import_data.set_editor_property('custom_sample_rate',24)
    anim=imp('A_'+who+'_Beach','Performances','.fbx',ui); assert abs(anim.get_play_length()-60)<.1
    pose=u.AnimPoseExtensions.get_anim_pose_at_time(anim,0.,u.AnimPoseEvaluationOptions())
    root=u.AnimPoseExtensions.get_ref_bone_pose(pose,'Root',u.AnimPoseSpaces.LOCAL)
    c=anim.controller;c.open_bracket('Seat and blink performance',False)
    assert c.set_bone_track_keys('Root',[root.translation],[root.rotation],[root.scale3d],False)
    name=next(n for n in mesh.get_all_morph_target_names() if str(n).endswith('Fcl_EYE_Close'))
    ident=u.AnimationCurveIdentifier();ident.set_curve_identifier(name,u.RawCurveTrackTypes.RCT_FLOAT)
    if not u.AnimationLibrary.does_curve_exist(anim,name,u.RawCurveTrackTypes.RCT_FLOAT):assert c.add_curve(ident,4,False)
    times=[4.6,11.4,18.5,26.6,35.8,41.2,49.1,55.6] if who=='Jay' else [3.1,9.5,16.3,22.8,31.6,38.3,47.8,53.4,59.2]
    pts=[(0.,0.)]+[(t+dt,v) for t in times for dt,v in [(-.115,.065),(-.02,.84),(0.,.98),(.075,.43),(.16,.065)]]+[(60.,0.)]
    assert c.set_curve_keys(ident,[u.RichCurveKey(time=t,value=v,interp_mode=u.RichCurveInterpMode.RCIM_LINEAR) for t,v in pts],False)
    morphs=list(mesh.get_all_morph_target_names())
    def expression(suffix,points):
        n=next(n for n in morphs if str(n).endswith(suffix))
        ident=u.AnimationCurveIdentifier();ident.set_curve_identifier(n,u.RawCurveTrackTypes.RCT_FLOAT)
        if not u.AnimationLibrary.does_curve_exist(anim,n,u.RawCurveTrackTypes.RCT_FLOAT):assert c.add_curve(ident,4,False)
        assert c.set_curve_keys(ident,[u.RichCurveKey(time=t,value=v,interp_mode=u.RichCurveInterpMode.RCIM_CUBIC) for t,v in points],False)
    offset=.84 if who=='Jay' else 0
    expression('Fcl_BRW_Surprised',[(0.,.018),(15.9+offset,.018),(18.1+offset,.19),(20.8+offset,.13),(25.3+offset,.05),(31.8,.024),(44.1+offset,.035),(47.8+offset,.14),(53.1,.07),(60.,.04)])
    expression('Fcl_MTH_Up',[(0.,.025),(16.+offset,.028),(19.6+offset,.04),(22.9+offset,.15 if who=='Neoma' else .105),(27.2+offset,.067),(35.,.03),(52.,.045),(60.,.032)])
    c.close_bracket(False);E.save_loaded_asset(anim,False)
    pose=u.AnimPoseExtensions.get_anim_pose_at_time(anim,26.,u.AnimPoseEvaluationOptions())
    for bone in ['J_Bip_C_Hips','J_Bip_C_Head','J_Bip_R_Foot','J_Bip_R_Hand']:
        print('SEAT_BONE',who,bone,u.AnimPoseExtensions.get_bone_pose(pose,bone,u.AnimPoseSpaces.WORLD).translation)
foam=imp('T_SwashLace','Materials','.png')
foam.set_editor_property('srgb',False);E.save_loaded_asset(foam,False)
shell_color=imp('T_CoastShellSand','Materials','.jpg')
shell_normal=imp('T_CoastShellSand_N','Materials','.jpg')
shell_normal.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_NORMALMAP);shell_normal.set_editor_property('srgb',False);E.save_loaded_asset(shell_normal,False)
for n in ['SW_StrandAndBreeze','SW_StrangeWorld_Entrance']:imp(n,'Audio','.wav')
mpc=asset('MPC_BeachTime','Materials',u.MaterialParameterCollection,u.MaterialParameterCollectionFactoryNew)
if not mpc.get_scalar_parameter_names():
    params=[]
    for name,val in [('TideSeconds',0.),('OrbRadiance',0.)]:
        p=u.CollectionScalarParameter();p.set_editor_property('parameter_name',name);p.set_editor_property('default_value',val);params.append(p)
    mpc.set_editor_property('scalar_parameters',params);E.save_loaded_asset(mpc,False)
def node(cls,**kw):
    e=L.create_material_expression(m,cls,-400,0)
    for k,v in kw.items():e.set_editor_property(k,v)
    return e
def custom(code,inputs):
    e=node(u.MaterialExpressionCustom,code=code,output_type=u.CustomMaterialOutputType.CMOT_FLOAT3)
    pins=[]
    for n in inputs:
        pin=u.CustomInput();pin.set_editor_property('input_name',n);pins.append(pin)
    e.set_editor_property('inputs',pins)
    for n,val in inputs.items():assert L.connect_material_expressions(val,'',e,n)
    return e
def prop(e,n):assert L.connect_material_property(e,'',getattr(u.MaterialProperty,'MP_'+n))
def tint(c):return node(u.MaterialExpressionConstant3Vector,constant=u.LinearColor(*c,1))
def parameter(n):return node(u.MaterialExpressionCollectionParameter,collection=mpc,parameter_name=n)
noise=(author/'noise.ush').read_text()
for name in ['AstralSky','TideAndShellSand','WindBentOats','MaritimeScrub','CoastalCanopy','Shell','SilentOrange','AmberCorona','SaltSpray','WrackLine','Cockle']:
    m=asset('M_'+name,'Materials',u.Material,u.MaterialFactoryNew)
    L.delete_all_material_expressions(m);m.set_editor_property('two_sided',True)
    if name in ('AstralSky','SilentOrange','AmberCorona','SaltSpray'):m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
    world=node(u.MaterialExpressionWorldPosition)
    if name=='AstralSky':
        ray=node(u.MaterialExpressionCameraVectorWS)
        prop(custom(noise+(author/'sky.ush').read_text(),{'View':ray,'Cam':node(u.MaterialExpressionCameraPositionWS),'Viewport':node(u.MaterialExpressionViewSize),'Clock':parameter('TideSeconds')}),'EMISSIVE_COLOR')
    elif name=='TideAndShellSand':
        uv=node(u.MaterialExpressionCustom,code='return float2(.88*P.x+.48*P.y,-.48*P.x+.88*P.y)/134.;',output_type=u.CustomMaterialOutputType.CMOT_FLOAT2)
        pin=u.CustomInput();pin.set_editor_property('input_name','P');uv.set_editor_property('inputs',[pin]);L.connect_material_expressions(world,'',uv,'P')
        color_sample=node(u.MaterialExpressionTextureSample,texture=shell_color);normal_sample=node(u.MaterialExpressionTextureSample,texture=shell_normal,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_NORMAL)
        for e in [color_sample,normal_sample]:assert L.connect_material_expressions(uv,'',e,'')
        prop(custom('return normalize(lerp(float3(0,0,1),N,0.44*saturate((P.x+.145*P.y+300.)/250.)));',{'P':world,'N':normal_sample}),'NORMAL')
        foam_uv=node(u.MaterialExpressionCustom,code='return float2(P.x+.16*P.y+7.5*sin(.43*T),-.21*P.x+P.y-4.7*T)/119.;',output_type=u.CustomMaterialOutputType.CMOT_FLOAT2)
        pins=[]
        for n_ in ['P','T']:
            pin=u.CustomInput();pin.set_editor_property('input_name',n_);pins.append(pin)
        foam_uv.set_editor_property('inputs',pins);L.connect_material_expressions(world,'',foam_uv,'P');L.connect_material_expressions(parameter('TideSeconds'),'',foam_uv,'T')
        lace=node(u.MaterialExpressionTextureSample,texture=foam,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
        assert L.connect_material_expressions(foam_uv,'',lace,'')
        surf=custom(noise+(author/'tide.ush').read_text(),{'P':world,'Clock':parameter('TideSeconds'),'Cam':node(u.MaterialExpressionCameraPositionWS),'ShellColor':color_sample,'Lace':lace})
        prop(surf,'EMISSIVE_COLOR');prop(custom('return saturate(P.x*.0003-P.y*.00007+.1)*float3(.07,.067,.055);',{'P':world}),'BASE_COLOR')
        prop(custom((author/'displacement.ush').read_text(),{'P':world,'Clock':parameter('TideSeconds')}),'WORLD_POSITION_OFFSET')
        prop(node(u.MaterialExpressionConstant,r=.93),'ROUGHNESS')
        prop(node(u.MaterialExpressionConstant,r=.05),'SPECULAR')
    elif name=='SilentOrange':
        prop(custom((author/'ember.ush').read_text(),{'Eye':node(u.MaterialExpressionCameraVectorWS),'N':node(u.MaterialExpressionPixelNormalWS),'Gain':parameter('OrbRadiance'),'Clock':parameter('TideSeconds')}),'EMISSIVE_COLOR')
    elif name=='AmberCorona':
        m.set_editor_property('blend_mode',u.BlendMode.BLEND_ADDITIVE);m.set_editor_property('two_sided',False)
        prop(custom('float mu=saturate(dot(normalize(Eye),normalize(N)));float r=sqrt(saturate(1-mu*mu));float veil=(.32*exp(-5.6*r)+.018*exp(-2.4*r))*(1-smoothstep(.68,1.,r));return Gain*float3(1.,lerp(.055,.205,mu),.007)*veil;',{'Eye':node(u.MaterialExpressionCameraVectorWS),'N':node(u.MaterialExpressionPixelNormalWS),'Gain':parameter('OrbRadiance')}),'EMISSIVE_COLOR')
        prop(node(u.MaterialExpressionConstant,r=1.),'OPACITY')
    elif name=='CoastalCanopy':
        m.set_editor_property('used_with_instanced_static_meshes',True)
        surface=custom('float3 wood=lerp(float3(.073,.055,.035),float3(.24,.195,.13),C.g);float3 leaf=lerp(float3(.043,.10,.08),float3(.21,.27,.15),C.g);float3 fan=lerp(float3(.10,.17,.12),float3(.32,.35,.20),C.g);return lerp(lerp(wood,leaf,smoothstep(.18,.50,C.r)),fan,smoothstep(.74,.93,C.r))*(.72+.28*C.b);',{'C':node(u.MaterialExpressionVertexColor)})
        prop(surface,'BASE_COLOR')
        prop(custom('return Albedo*float3(.082,.113,.139);',{'Albedo':surface}),'EMISSIVE_COLOR')
        prop(node(u.MaterialExpressionConstant,r=.78),'ROUGHNESS')
        prop(custom('float wind=(sin(.013*P.x+.008*P.y+Clock*.85)+.36*sin(.03*P.y+1.56*Clock))*1.2*C.b*C.b;return float3(wind,.32*wind,0);',{'C':node(u.MaterialExpressionVertexColor),'P':world,'Clock':parameter('TideSeconds')}),'WORLD_POSITION_OFFSET')
    elif name=='SaltSpray':
        m.set_editor_property('blend_mode',u.BlendMode.BLEND_ADDITIVE)
        prop(custom('float wind=.5+.5*sin(.041*P.x-.012*P.y-.84*Clock+1.2*sin(P.y*.0019));float shimmer=pow(wind,3.5);return float3(.23,.32,.41)*shimmer;',{'P':world,'Clock':parameter('TideSeconds')}),'EMISSIVE_COLOR')
        prop(node(u.MaterialExpressionConstant,r=.62),'OPACITY')
        prop(custom('float a=.84*Clock-.017*P.x+.007*P.y;return float3(8*sin(a)+4*sin(.53*a+P.y*.019),6*cos(a*.79+P.x*.009),12*sin(a)+4*cos(.028*P.y+.95*Clock));',{'P':world,'Clock':parameter('TideSeconds')}),'WORLD_POSITION_OFFSET')
    elif name=='Cockle':
        c=custom(noise+'''float variation=F.noise(P.xy*.106)+.23*F.noise(P.xy*1.7);
float3 shell=lerp(float3(.13,.105,.071),float3(.51,.44,.34),saturate(variation));
return shell*(.85+.15*F.noise(P.xy*6.1));''',{'P':world})
        prop(c,'BASE_COLOR');prop(custom('return A*float3(.065,.078,.11);',{'A':c}),'EMISSIVE_COLOR')
        prop(node(u.MaterialExpressionConstant,r=.35),'ROUGHNESS')
    elif name=='WrackLine':
        c=custom(noise+'return lerp(float3(.055,.043,.030),float3(.48,.43,.36),smoothstep(.35,.72,F.noise(P.xy*.055)));',{'P':world})
        prop(c,'BASE_COLOR');prop(custom('return A*float3(.081,.101,.124);',{'A':c}),'EMISSIVE_COLOR')
        prop(node(u.MaterialExpressionConstant,r=.78),'ROUGHNESS')
    elif name=='MaritimeScrub':
        prop(custom(noise+'return lerp(float3(.018,.032,.021),float3(.13,.146,.091),F.fb(P.xy*.11));',{'P':world}),'BASE_COLOR');prop(tint((.006,.009,.009)),'EMISSIVE_COLOR')
    elif name=='Shell':
        prop(tint((.28,.29,.30)),'BASE_COLOR');prop(tint((.067,.072,.079)),'EMISSIVE_COLOR')
    else:
        prop(custom(noise+'return lerp(float3(.073,.086,.046),float3(.34,.30,.15),F.fb(P.xy*.032));',{'P':world}),'BASE_COLOR')
        prop(tint((.007,.010,.012)),'EMISSIVE_COLOR')
        prop(custom('return float3(1.2*sin(P.z*.017+P.x*.012+Clock*1.2)+.65*sin(Clock*1.6+P.y*.024),0,0);',{'P':world,'Clock':parameter('TideSeconds')}),'WORLD_POSITION_OFFSET')
    L.layout_material_expressions(m);L.recompile_material(m);assert E.save_loaded_asset(m,False)
print('BEACH_ASSETS_READY')
# Preserve the original texture and roughness overrides; add pose-specific cloth settling in the beach map.
import json
source_mat='/Game/AetherMecha/Characters/Neoma/Materials/'
mpath=B+'/Materials/M_SeatedDrape'
m=E.load_asset(mpath) if E.does_asset_exist(mpath) else E.duplicate_asset(source_mat+'M_NM_Surface',mpath)
# Re-use the copied material graph and replace only the World Position Offset output.
w=L.get_material_property_input_node(m,u.MaterialProperty.MP_WORLD_POSITION_OFFSET)
if w:
    w.set_editor_property('code',(author/'drape.ush').read_text())
else:
    w=custom((author/'drape.ush').read_text(),{'P':node(u.MaterialExpressionWorldPosition),'Rest':node(u.MaterialExpressionPreSkinnedPosition),'Base':node(u.MaterialExpressionActorPositionWS),'Fiber':node(u.MaterialExpressionScalarParameter,parameter_name='Fiber',default_value=0.),'SeatDepth':node(u.MaterialExpressionScalarParameter,parameter_name='SeatDepth',default_value=-json.loads((src/'Neoma_seat.json').read_text())['vertical_cm'])})
prop(w,'WORLD_POSITION_OFFSET');L.layout_material_expressions(m);L.recompile_material(m);E.save_loaded_asset(m,False)
for k in ('Ivory','Linen','Hair','Champagne'):
    p=B+'/Materials/MI_Seated_'+k
    mi=E.load_asset(p) if E.does_asset_exist(p) else E.duplicate_asset(source_mat+'MI_NM_'+k,p)
    L.set_material_instance_parent(mi,m);L.set_material_instance_scalar_parameter_value(mi,'Fiber',1. if k in ('Hair','Champagne') else 0.)
    L.set_material_instance_scalar_parameter_value(mi,'SeatDepth',-json.loads((src/'Neoma_seat.json').read_text())['vertical_cm'])
    L.update_material_instance(mi);E.save_loaded_asset(mi,False)
print('SEATED_DRAPE_READY')

for plant in plants:
    ft=asset('FT_'+plant,'Meshes',u.FoliageType_InstancedStaticMesh,u.FoliageType_InstancedStaticMeshFactory)
    ft.set_editor_property('mesh',E.load_asset(B+'/Meshes/SM_'+plant))
    ft.set_editor_property('override_materials',[E.load_asset(B+'/Materials/M_CoastalCanopy')])
    E.save_loaded_asset(ft,False)
print('COASTAL_FOLIAGE_READY')

# Bind beach-only portrait meshes to the established skeletons and retain each authored material slot.
flax={k:imp('T_Portrait'+v,'Materials','.png') for k,v in [('Hair','Flax'),('Champagne','Champagne')]}
for who,base in [('Neoma','Neoma/SK_Neoma'),('Jay','Jay/PreAetherMecha/SK_Jay_Pre_AetherMecha')]:
    original=E.load_asset('/Game/AetherMecha/Characters/'+base)
    ui=u.FbxImportUI()
    for k,v in dict(automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_SKELETAL_MESH,import_mesh=True,import_as_skeletal=True,import_animations=False,import_materials=False,import_textures=False,create_physics_asset=False,skeleton=original.skeleton).items():ui.set_editor_property(k,v)
    data=ui.skeletal_mesh_import_data
    data.set_editor_property('import_morph_targets',True);data.set_editor_property('normal_import_method',u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
    data.set_editor_property('threshold_position',.00001);data.set_editor_property('morph_threshold_position',.00001)
    portrait=imp('SK_'+who+'_BeachPortrait','Meshes','.fbx',ui)
    assert portrait.skeleton==original.skeleton
    expected={str(v) for v in original.get_all_morph_target_names()}
    actual={str(v) for v in portrait.get_all_morph_target_names()}
    assert expected.issubset(actual),(who, sorted(expected-actual),sorted(actual)[:4])
    source={str(slot.material_slot_name):slot.material_interface for slot in original.materials}
    slots=portrait.materials
    for i,slot in enumerate(slots):
        slotname=str(slot.material_slot_name)
        material=source[slotname]
        key=slotname.split('_',1)[1]
        if who=='Neoma' and key in ('Hair','Champagne','Linen','Ivory'):
            material=E.load_asset(B+'/Materials/MI_Seated_'+key)
        if key in ('Face','Body','Skin','Hair','Champagne','Lock','EyeLight','Catchlight'):
            path=B+'/Materials/MI_Portrait_'+who+'_'+key
            mi=E.load_asset(path) if E.does_asset_exist(path) else E.duplicate_asset(material.get_path_name().split('.')[0],path)
            if key in ('Face','Body','Skin','EyeLight','Catchlight'):
                skin=key in ('Face','Body','Skin')
                parent=material.parent
                master=B+'/Materials/M_Portrait_'+who+('_Skin' if skin else '_EyeLight')
                m=E.load_asset(master) if E.does_asset_exist(master) else E.duplicate_asset(parent.get_path_name().split('.')[0],master)
                if skin:
                    m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_PREINTEGRATED_SKIN)
                    if not L.get_material_property_input_node(m,u.MaterialProperty.MP_SUBSURFACE_COLOR):
                        prop(tint((.28,.114,.073)),'SUBSURFACE_COLOR');prop(node(u.MaterialExpressionConstant,r=.78),'OPACITY')
                elif not L.get_material_property_input_node(m,u.MaterialProperty.MP_EMISSIVE_COLOR):
                    prop(tint((.205,.206,.206)),'EMISSIVE_COLOR')
                L.recompile_material(m);E.save_loaded_asset(m,False);L.set_material_instance_parent(mi,m)
                if skin:
                    L.set_material_instance_scalar_parameter_value(mi,'Roughness',.54)
                    L.set_material_instance_scalar_parameter_value(mi,'Specular',.30)
            else:
                if who=='Neoma':
                    L.set_material_instance_texture_parameter_value(mi,'Surface',flax[key])
                L.set_material_instance_scalar_parameter_value(mi,'Roughness',.64 if who=='Neoma' else .57)
                L.set_material_instance_scalar_parameter_value(mi,'Specular',.105 if who=='Neoma' else .20)
            L.update_material_instance(mi);E.save_loaded_asset(mi,False)
            material=mi
        slot.material_interface=material;slots[i]=slot
    assert len(source)==len(slots)
    portrait.set_editor_property('materials',slots);E.save_loaded_asset(portrait,False)
    print('PORTRAIT_READY',who,len(actual),u.get_editor_subsystem(u.SkeletalMeshEditorSubsystem).get_num_verts(portrait,0))
