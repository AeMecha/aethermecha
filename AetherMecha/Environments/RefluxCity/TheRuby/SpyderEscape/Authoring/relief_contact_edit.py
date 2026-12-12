"""Ground the tin in the measured water plane and let sound and eyelines lead two cuts."""
import json
import math
from pathlib import Path
import unreal as u
import relief_visual_refinements as r
from relief_cues import ramp

source=Path(__file__).resolve().parents[1]/'Source/Relief'

def import_asset(filename,name,options=None,refresh=False):
    path=r.FOLDER+'/'+name
    if refresh or not r.E.does_asset_exist(path):
        task=u.AssetImportTask()
        task.filename=str(source/filename);task.destination_path=r.FOLDER;task.destination_name=name
        task.automated=True;task.save=True;task.replace_existing=refresh
        if options:task.options=options
        r.T.import_asset_tasks([task])
    return r.asset(path)

def ground_tin():
    orig=r.lookup('Evacuee 16 | dented latch-top lunch tin')
    u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
    op=u.FbxImportUI();op.automated_import_should_detect_type=False;op.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH
    op.import_as_skeletal=False;op.import_materials=False;op.import_textures=False
    op.static_mesh_import_data.combine_meshes=True;op.static_mesh_import_data.auto_generate_collision=False
    op.static_mesh_import_data.normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS
    mesh=import_asset('SM_Shift_DentedRim.fbx','SM_Shift_DentedRim',op)
    origmesh=orig.static_mesh_component.static_mesh
    old={str(s.material_slot_name):orig.static_mesh_component.get_material(j) for j,s in enumerate(origmesh.static_materials)}
    for j,s in enumerate(mesh.static_materials):mesh.set_material(j,old[str(s.material_slot_name)])
    assert r.E.save_loaded_asset(mesh,False)
    points=set()
    for j in range(mesh.get_num_sections(0)):
        points.update(tuple(v.to_tuple()) for v in u.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,0,j)[0])
    ob=r.new('drain | pressed edge of the fallen lunch tin',u.StaticMeshActor,(-250,-130,24))
    comp=ob.static_mesh_component;comp.set_static_mesh(mesh);comp.set_cast_shadow(True);comp.set_lighting_channels(True,True,False)
    for j,s in enumerate(mesh.static_materials):comp.set_material(j,old[str(s.material_slot_name)])
    r.hide(r.bind(orig),186,210);r.visibility(r.bind(ob),[(186,210)])
    theta=-19+6*math.sin(107*.14)
    x,y=-286.582,-179.888
    rows=[];contacts={};pressure=[]
    for f in range(186,210):
        t=f-186;k=min(1,t/20);d=1-(1-k)**2.3
        sway=math.sin(t*.75)*math.exp(-t*.11)
        roll=72*(1-ramp(f,191,204))+10*sway
        pitch=-(7.5*(1-ramp(f,189,206))+3.1*sway)
        spin=theta+74+d*331
        rot=u.Rotator(roll=roll,pitch=pitch,yaw=spin)
        ax=u.MathLibrary.greater_greater_vector_rotator(r.V(1,0,0),rot);ay=u.MathLibrary.greater_greater_vector_rotator(r.V(0,1,0),rot);az=u.MathLibrary.greater_greater_vector_rotator(r.V(0,0,1),rot)
        pt=min(points,key=lambda a:a[0]*ax.z+a[1]*ay.z+a[2]*az.z)
        edge=u.MathLibrary.greater_greater_vector_rotator(r.V(*pt),rot);cx=x+25+74*d+1.65*sway;cy=y+52+36*d-1.20*sway
        cz=3.94-edge.z;contacts[f]=(cx+edge.x,cy+edge.y,4.22)
        # Average the near-ground vertices so the damp contact patch travels continuously with the rim.
        near=[(v,max(0.,1-(v[0]*ax.z+v[1]*ay.z+v[2]*az.z-edge.z)/.60)) for v in points if v[0]*ax.z+v[1]*ay.z+v[2]*az.z-edge.z<.60]
        w=sum(k for _,k in near)
        centre=r.V(*(sum(v[j]*k for v,k in near)/w for j in range(3)))
        c=u.MathLibrary.greater_greater_vector_rotator(centre,rot);settled=ramp(f,199,205)
        pressure.append((f,(cx+c.x,cy+c.y,4.18,0,0,spin,(8.6+14*settled)/100,(6.4+14*settled)/100,.01)))
        rows.append((f,(cx,cy,cz,roll,pitch,spin,1,1,1)))
    r.transform(r.bind(ob),rows,(186,210))
    patch=r.geo('drain | wet pressure at the rim','Plane',contact_material(False).get_path_name(),(0,0,4.18),(1,1,1),[(186,210)])
    patch.static_mesh_component.set_editor_property('translucency_sort_priority',4)
    r.transform(r.bind(patch),pressure,(186,210))
    for f,duration,size in [(186,18,29),(200,10,18)]:
        p=contacts[f];span=(f,f+duration)
        ring=r.geo('drain | wet rim ripple '+str(f),'Plane',contact_material(True).get_path_name(),p,(2,2,1),[span])
        ring.static_mesh_component.set_editor_property('translucency_sort_priority',5)
        r.transform(r.bind(ring),[(j,(*p,0,0,20,(2+size*(j-f)/duration)/100,(1.3+size*.69*(j-f)/duration)/100,.01)) for j in range(*span)],span)
    print('TIN SUPPORT',len(points),contacts[186],contacts[200],rows[-1])

def contact_material(ring):
    name='M_Rail_DrainRipple' if ring else 'M_Rail_RimPressure'
    path=r.FOLDER+'/'+name
    if r.E.does_asset_exist(path):return r.asset(path)
    m=r.T.create_asset(name,r.FOLDER,u.Material,u.MaterialFactoryNew());M=u.MaterialEditingLibrary
    m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
    m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
    m.set_editor_property('two_sided',True)
    uv=M.create_material_expression(m,u.MaterialExpressionTextureCoordinate)
    inp=u.CustomInput();inp.set_editor_property('input_name','UV')
    node=M.create_material_expression(m,u.MaterialExpressionCustom)
    node.set_editor_property('inputs',[inp]);node.set_editor_property('output_type',u.CustomMaterialOutputType.CMOT_FLOAT1)
    code=('float2 p=2.*UV-1.; float d=length(p); float ridge=(d-.73)/.038; return .54*exp(-ridge*ridge)*(.34+.66*smoothstep(-.68,.68,p.x*.48-p.y));' if ring else
          'float2 p=2.*UV-1.; float d=dot(p,p); return .90*exp(-2.5*d)*(1.-smoothstep(.64,1.,d));')
    node.set_editor_property('code',code);assert M.connect_material_expressions(uv,'',node,'UV')
    assert M.connect_material_property(node,'',u.MaterialProperty.MP_OPACITY)
    rgb=M.create_material_expression(m,u.MaterialExpressionConstant3Vector)
    rgb.set_editor_property('constant',u.LinearColor(*((.25,.31,.30,1) if ring else (.0015,.002,.0021,1))))
    assert M.connect_material_property(rgb,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
    M.recompile_material(m);assert r.E.save_loaded_asset(m,False)
    return m

def edge_material():
    name='M_Rail_ReflectedHeartbeat';path=r.FOLDER+'/'+name
    if r.E.does_asset_exist(path):return r.asset(path)
    import relief_revenant_heartbeat as heart
    m=r.T.create_asset(name,r.FOLDER,u.Material,u.MaterialFactoryNew());M=u.MaterialEditingLibrary
    clock=M.create_material_expression(m,u.MaterialExpressionCollectionParameter);clock.set_editor_property('collection',heart.clock_asset());clock.set_editor_property('parameter_name','MasterSeconds')
    inp=u.CustomInput();inp.set_editor_property('input_name','Seconds')
    node=M.create_material_expression(m,u.MaterialExpressionCustom);node.set_editor_property('inputs',[inp]);node.set_editor_property('output_type',u.CustomMaterialOutputType.CMOT_FLOAT3)
    node.set_editor_property('code','float d=Seconds*24.-1342.; float pulse=exp(-d*d/(d<0.?7.:12.)); return float3(1.72,.24,.026)*pulse;')
    assert M.connect_material_expressions(clock,'',node,'Seconds');assert M.connect_material_property(node,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
    base=M.create_material_expression(m,u.MaterialExpressionConstant3Vector);base.set_editor_property('constant',u.LinearColor(.037,.031,.027,1))
    assert M.connect_material_property(base,'',u.MaterialProperty.MP_BASE_COLOR)
    M.recompile_material(m);assert r.E.save_loaded_asset(m,False)
    return m

def eyes_and_grille():
    span=(1334,1345)
    p=(65,3765,136);at=(37.8,3824,143)
    cam=r.new('inspection grille from the refuge',u.CineCameraActor,p)
    cam.set_actor_rotation(u.MathLibrary.find_look_at_rotation(r.V(*p),r.V(*at)),False)
    cc=cam.get_cine_camera_component();ref=r.lookup('Lock Nine standalone | Wren sees it').get_cine_camera_component()
    cc.filmback=ref.filmback;cc.post_process_settings=ref.post_process_settings
    cc.current_focal_length=49;cc.current_aperture=4.5;cc.post_process_blend_weight=1.
    fs=cc.focus_settings;fs.focus_method=u.CameraFocusMethod.MANUAL;fs.manual_focus_distance=math.dist(p,at);fs.smooth_focus_changes=False;cc.focus_settings=fs
    r.visibility(r.bind(cam),[span])
    edge=edge_material().get_path_name()
    for j,(x,y,z,h,w) in enumerate([(48.48,3817.40,143,12.2,.15),(48.63,3817.55,145,5.3,.12)]):
        r.geo('jamb | reflected artery '+str(j),'Cube',edge,(x,y,z),(w,.18,h),[span])
    r.geo('grille | thin return on the first vertical wire','Cylinder',edge,(35.99,3827.82,143.3),(.15,.14,8.4),[span])
    r.light('single pulse from beyond the grille',(39,3808,144),at,(1,.162,.024),(6,2),43,[(1334,0),(1338,.35),(1342,3.6),(1344,.8)],span)
    for label,ob in r.actors.items():
        if label.startswith(('Inspection bay |','Lock Nine standalone | inspection subject |')) and not isinstance(ob,u.Light):
            r.hide(r.bind(ob),*span)
    span=(1345,1362)
    cb=r.camera('Wren sees it',span,lambda f:((27+(f-1345)*.135,3806-(f-1345)*.06,129.7),(94.4,3775.5,123.0+(f-1345)*.035)),[(1345,75),(1361,72.1)])
    r.prop(cb,'CurrentFocalLength',[(1345,53),(1361,55)],span)
    r.light('jamb bounce in Wrens near eye',(57,3790,142),(95,3776,125),(1,.17,.064),(14,4),105,[(1345,13),(1349,8),(1361,6)],span)
    return cam

def edits(master,cam):
    sequences=[s.get_sequence() for s in master.find_tracks_by_type(u.MovieSceneCinematicShotTrack)[0].get_sections()]
    body=next(s for s in sequences if s.get_name().startswith('LS_LockNine_Standalone_Performance'))
    tr=body.find_tracks_by_type(u.MovieSceneCameraCutTrack)[0]
    cuts={s.get_start_frame():s for s in tr.get_sections()}
    if 763 in cuts:
        tr.remove_section(cuts[750]);cuts[763].set_start_frame(750)
    if 1140 in cuts:cuts[1140].set_start_frame(1145)
    b=next((b for b in body.get_possessables() if str(b.get_display_name())==cam.get_actor_label()),None) or body.add_possessable(cam)
    approach=next(s for s in tr.get_sections() if s.get_start_frame()<1117 and s.get_end_frame()>=1117)
    approach.set_end_frame(1117)
    for lo,hi,bid in [(1117,1128,body.get_binding_id(b)),(1128,1145,cuts[1166].get_camera_binding_id())]:
        s=cuts.get(lo) or tr.add_section();s.set_range(lo,hi);s.set_camera_binding_id(bid)
    assert r.E.save_loaded_asset(body,False)
    print('EDIT',body.get_name(),[(s.get_start_frame(),s.get_end_frame()) for s in tr.get_sections() if 700<s.get_start_frame()<805 or 1080<=s.get_start_frame()<1192])

def install(master):
    r.actors={o.get_actor_label():o for o in r.A.get_all_level_actors()}
    r.begin('PhysicalContact');ground_tin();cam=eyes_and_grille();edits(master,cam)
    assert r.E.save_loaded_asset(r.seq,False)
    sound=import_asset('LockNine_ContactMix.wav','SW_LockNine_ContactMix',refresh=True)
    assert abs(sound.duration-r.FRAMES/24)<.001
    sound.set_sound_asset_compression_type(u.SoundAssetCompressionType.PCM)
    sound.set_editor_property('loading_behavior',u.SoundWaveLoadingBehavior.FORCE_INLINE)
    assert r.E.save_loaded_asset(sound,False)
    master.find_tracks_by_type(u.MovieSceneAudioTrack)[0].get_sections()[0].set_sound(sound)
    r.attach(master);assert r.E.save_loaded_asset(master,False)

