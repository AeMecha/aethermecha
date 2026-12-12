"""Light Azure Gate and re-letter its practical signage in a private copy of the approved cut."""
from pathlib import Path
import sys
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'KilnFoundry'))
from scene import *
out=here.parents[1]/'Source/AzureGate'
destination=root+'/AzureGate'
render=Path('/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/AzureGate')
folder=destination+'/Materials'
def variant(mat,name):
    return duplicate(mat.get_path_name(),folder+'/'+name)
def graph(mat):
    nodes=set()
    def visit(n):
        if n and n not in nodes:
            nodes.add(n)
            for upstream in M.get_inputs_for_material_expression(mat,n):visit(upstream)
    for pin in [u.MaterialProperty.MP_BASE_COLOR,u.MaterialProperty.MP_EMISSIVE_COLOR,u.MaterialProperty.MP_OPACITY]:
        visit(M.get_material_property_input_node(mat,pin))
    return nodes
def set_art(mat,stem):
    key=stem.replace('T_Hero_','').replace('T_BG_','').replace('T_KG_','')
    m=variant(mat,'M_Azure_'+key);tex=import_asset(out/(stem+'.png'),folder)
    tex.set_editor_property('never_stream',True);tex.set_editor_property('mip_gen_settings',u.TextureMipGenSettings.TMGS_SHARPEN2);tex.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_BC7);save(tex)
    nodes=[n for n in graph(m) if isinstance(n,(u.MaterialExpressionTextureObject,u.MaterialExpressionTextureSample)) and n.get_editor_property('texture')]
    assert len(nodes)==1,(key,nodes)
    nodes[0].set_editor_property('texture',tex);M.recompile_material(m);save(m);return m
def blue(mat,power=.9):
    if isinstance(mat,u.MaterialInstanceConstant):
        p=variant(mat,'MI_Azure_'+mat.get_name().split('_')[-1])
        M.set_material_instance_vector_parameter_value(p,'Phosphor',u.LinearColor(.028,.22,.97,1))
        M.set_material_instance_scalar_parameter_value(p,'Radiance',power);M.update_material_instance(p);save(p);return p
    m=variant(mat,'M_Azure_'+mat.get_name().removeprefix('M_'))
    pin=u.MaterialProperty.MP_EMISSIVE_COLOR;inp=M.get_material_property_input_node(m,pin)
    if inp and not (isinstance(inp,u.MaterialExpressionCustom) and 'max(max(In.r,In.g)' in str(inp.get_editor_property('code'))):
        port=M.get_material_property_input_node_output_name(m,pin)
        ex=M.create_material_expression(m,u.MaterialExpressionCustom);ex.set_editor_property('output_type',u.CustomMaterialOutputType.CMOT_FLOAT3)
        ex.set_editor_property('code','return max(max(In.r,In.g),In.b)*float3(.028,.205,.96)*'+str(float(power))+';')
        i=u.CustomInput();i.set_editor_property('input_name','In');ex.set_editor_property('inputs',[i]);assert M.connect_material_expressions(inp,port,ex,'In');assert M.connect_material_property(ex,'',pin)
        M.recompile_material(m);save(m)
    return m
def optics(c):
    m=variant(c.get_material(0),'M_Azure_Condensate')
    expr=next(n for n in graph(m) if isinstance(n,u.MaterialExpressionCustom) and 'floorLayer' in n.get_editor_property('code'))
    code=(here.parent/'station_drift.ush').read_text()
    code=code.replace('density+=response*bow', '''// Fine, ankle-height drift over the public side of the platform; the cab and boarding edge stay clear.
    float bench=exp(-pow((world.y-53.0)/2.24,2.));
    float ground=world.z+44.43-.13*sin(.43*world.x-T*.27+.8*layers);
    density+=.28*bench*exp(-ground*ground/.12)*edge*(.20+.80*smoothstep(.22,.68,layers));
    density+=response*bow''').replace('float3(.045,.061,.088),float3(.129,.176,.216)','float3(.012,.036,.095),float3(.041,.119,.287)').replace('float3(.34,.52,.68)','float3(.034,.178,.62)')
    expr.set_editor_property('code',code);M.recompile_material(m);save(m);c.set_material(0,m)
def rename(n):return n.replace('Kiln Gate','Azure Gate').replace('Kiln cab','Azure cab')
def stage():
    old=root+'/EX47E_DeckFit/'
    seq,actors=fork_level(old+'L_OpeningDream_EX47E_DeckFit',old+'LS_OpeningDream_EX47E_DeckFit',destination+'/L_OpeningDream_AzureGate',destination+'/LS_OpeningDream_AzureGate')
    u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
    canopy=actors['Kiln Gate | blue neon over canopy'].static_mesh_component
    stock={str(n):canopy.get_material(i) for i,n in enumerate(canopy.get_material_slot_names())}
    ui=u.FbxImportUI();ui.automated_import_should_detect_type=False;ui.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH;ui.import_as_skeletal=False;ui.import_materials=False;ui.import_textures=False;ui.static_mesh_import_data.auto_generate_collision=False
    mesh=import_asset(out/'SM_Neon_AzureGate.fbx',destination+'/Signs',ui);slots=mesh.static_materials
    for i,s in enumerate(slots):s.material_interface=stock[str(s.get_editor_property('imported_material_slot_name'))];slots[i]=s
    mesh.static_materials=slots;save(mesh);canopy.set_static_mesh(mesh)
    names={'M_KilnGate':'T_Hero_AzureGate','M_GateDispatch':'T_BG_ShiftBoard','M_LineDisplay':'T_Hero_Line','M_RailDestination':'T_Hero_Blind','M_KG_Stamp':'T_KG_Stamp','M_KG_Brake':'T_KG_Brake','M_KG_Traction':'T_KG_Traction','M_KG_Interlocks':'T_KG_Interlocks'}
    emit={'M_Ice':.74,'M_IceLamp':.72,'M_Amber':.75,'M_Signal':.84,'M_HeadlampLens':.86,'M_HeadlampAir':.89,'M_HoloPearl':.84,'M_HoloViolet':.73,'M_HoloWire':.84,'M_CabDial':.77,'M_CabHUD':.81,'M_CabRoute':.83,'M_CabGlass':.84,'M_QuietCar':.71,'M_SaloonPane':.63,'MI_KG_LED':3.8,'MI_KG_PilotGreen':1.65,'MI_KG_PilotAmber':1.50}
    mats={};lights={}
    for a in A.get_all_level_actors():
        n=a.get_actor_label();x,y,z=a.get_actor_location().to_tuple()
        local=n.startswith(('Kiln Gate','Platform','Boarding pool','Vault bounce','Cobalt side wash','Rail-side wash','Cab |')) or (-3300<x<3500 and 4600<y<6500 and -4700<z<-3450)
        if n=='Kiln Gate | moving fog over the track bed':optics(a.static_mesh_component)
        fog=a.get_component_by_class(u.LocalFogVolumeComponent) if 'platform haze' in n else None
        if fog:
            fog.set_editor_property('fog_albedo',u.LinearColor(.11,.34,.82,1));fog.set_editor_property('fog_emissive',u.LinearColor(.0004,.0016,.005,1))
        if n=='Kiln Gate | blue air below the hall':
            a.static_mesh_component.set_material(0,blue(a.static_mesh_component.get_material(0),.73))
        c=getattr(a,'light_component',None)
        if c and local:
            factor=.71
            rgb=(.028,.160,.86)
            if 'Cobalt' in n or 'Vault' in n:rgb=(.016,.105,.73);factor=.76
            if 'passengers' in n or 'bounce from canopy' in n:rgb=(.065,.27,.97);factor=.99
            if 'headlamp' in n or 'cab rim' in n:rgb=(.045,.22,1.);factor=.86
            if 'gantry' in n or 'sodium' in n:factor=.52
            c.set_light_color(u.LinearColor(*rgb,1));c.set_editor_property('use_temperature',False);c.set_intensity(c.intensity*factor)
            lights[c]=factor
        c=getattr(a,'static_mesh_component',None)
        if c:
            for i in range(c.get_num_materials()):
                orig=c.get_material(i)
                if not orig:continue
                k=orig.get_name()
                if k in names or (local and k in emit):
                    if k not in mats:mats[k]=set_art(orig,names[k]) if k in names else blue(orig,emit[k])
                    c.set_material(i,mats[k])
        if n in ('05 | Along platform four','05a | Traction pedals','05b | Lamps into condensate') or n.startswith('Kiln Gate | ') and isinstance(a,u.CineCameraActor):
            cam=a.get_cine_camera_component();pp=cam.post_process_settings
            pp.override_color_gain=True;pp.color_gain=u.Vector4(.72,.86,1.,1)
            cam.post_process_settings=pp;cam.post_process_blend_weight=1.
    # The station master animates practical intensities. Scale those keys as well.
    for b in seq.get_bindings():
        obs=seq.locate_bound_objects(b,world())
        if obs and obs[0] in lights:
            for tr in b.get_tracks():
                if str(getattr(tr,'get_property_name',lambda:'' )())=='Intensity':
                    for s in tr.get_sections():
                        for ch in s.get_all_channels():
                            for k in ch.get_keys():k.set_value(k.get_value()*lights[obs[0]])
        label=str(b.get_display_name())
        if rename(label)!=label:b.set_display_name(rename(label))
    for a in A.get_all_level_actors():
        name=a.get_actor_label();f=str(a.get_folder_path())
        if rename(name)!=name:a.set_actor_label(rename(name))
        if rename(f)!=f:a.set_folder_path(rename(f))
    for m in seq.get_marked_frames():
        if 'Kiln Gate' in str(m.label):
            idx=seq.find_marked_frame_by_label(m.label);m.label=rename(str(m.label));seq.delete_marked_frame(idx);seq.add_marked_frame(m)
    actors['Opening Dream | master sequence'].set_sequence(seq);save(seq);assert L.save_current_level()
    assert len(mats)>=16 and len(lights)>=35
    for name,lo,hi,base_name in [('Descent',504,696,'Descent'),('Approach',966,1080,'Approach'),('Platform',1080,1284,'Platform'),('Reveal',1440,1776,'Reveal'),('Proof',1156,1158,'Platform')]:
        cfg=duplicate(root+'/KilnFoundry/MRQ_'+base_name,destination+'/MRQ_'+name)
        setting=cfg.find_setting_by_class(u.MoviePipelineOutputSetting);setting.output_directory=u.DirectoryPath(str(render/name))
        setting.custom_start_frame=lo;setting.custom_end_frame=hi
        if name=='Proof':setting.output_resolution=u.IntPoint(1680,704)
        cv=cfg.find_setting_by_class(u.MoviePipelineConsoleVariableSetting)
        cv.add_or_update_console_variable('r.HairStrands.Strands',1.)
        save(cfg)
    print('EX47 SUCCESS',len(lights),list(mats))
stage()
