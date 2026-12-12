"""Fit the enclosed runner and its seated performance to the pursuit and exchange sequences."""
from pathlib import Path
import gzip,json,math,sys
import unreal as u
here=Path(__file__).resolve().parent;src=here.parent/'Source'
sys.path.insert(0,str(here));sys.path.insert(0,str(here.parents[1]/'SpyderTunnel/Authoring'))
from border_stage import curve,load,D
from pursuit_route import path,distance
from runner_exchange_gait import exchange_leg,exchange_height
from pursuit_stage import camera as pursuit_camera
from border_pursuit import VOICE
B='/Game/AetherMecha/Cinematics/RefluxCity/SpyderEscape'
E=u.EditorAssetLibrary;L=u.get_editor_subsystem(u.LevelEditorSubsystem);A=u.get_editor_subsystem(u.EditorActorSubsystem)
V=u.Vector;T=u.AssetToolsHelpers.get_asset_tools()
ride=json.loads((src/'Ride.json').read_text())
def glass():
    name='M_Runner_Canopy';folder=B+'/Set';path=folder+'/'+name
    if E.does_asset_exist(path):
        m=load(path);u.MaterialEditingLibrary.delete_all_material_expressions(m)
    else:m=T.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
    m.set_editor_property('two_sided',True)
    m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT);m.set_editor_property('translucency_lighting_mode',u.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
    lib=u.MaterialEditingLibrary;P=u.MaterialProperty
    def node(cls,**kw):
        n=lib.create_material_expression(m,cls)
        for k,v in kw.items():n.set_editor_property(k,v)
        return n
    def wire(n,p):assert lib.connect_material_property(n,'',p)
    color=lambda r,g,b:node(u.MaterialExpressionConstant3Vector,constant=u.LinearColor(r,g,b,1))
    num=lambda r:node(u.MaterialExpressionConstant,r=r)
    wire(color(.032,.078,.083),P.MP_BASE_COLOR);wire(num(.28),P.MP_ROUGHNESS);wire(num(.045),P.MP_SPECULAR)
    f=node(u.MaterialExpressionFresnel,exponent=3.4,base_reflect_fraction=.038)
    lerp=node(u.MaterialExpressionLinearInterpolate,const_a=.065,const_b=.34)
    assert lib.connect_material_expressions(f,'',lerp,'Alpha');wire(lerp,P.MP_OPACITY)
    mul=node(u.MaterialExpressionMultiply);lib.connect_material_expressions(f,'',mul,'A');lib.connect_material_expressions(color(.011,.031,.030),'',mul,'B');wire(mul,P.MP_EMISSIVE_COLOR)
    lib.recompile_material(m);assert E.save_loaded_asset(m,False);return m
def assets():
    canopy=glass();u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
    opt=u.FbxImportUI()
    for k,v in dict(automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH,import_as_skeletal=False,import_materials=False,import_textures=False).items():opt.set_editor_property(k,v)
    opt.static_mesh_import_data.combine_meshes=True;opt.static_mesh_import_data.auto_generate_collision=False
    for part in ['Cradle','PortUpper','StarboardUpper','PortLower','StarboardLower','PortFoot','StarboardFoot']:
        name='SM_Runner_'+part;task=u.AssetImportTask();task.filename=str(src/(name+'.fbx'));task.destination_path=B+'/Set';task.destination_name=name;task.automated=task.replace_existing=task.save=True;task.options=opt;T.import_asset_tasks([task]);a=load(B+'/Set/'+name)
        slots=[str(s.material_slot_name) for s in a.static_materials]
        if part=='Cradle':assert 'Canopy' in slots,slots
        for i,slot in enumerate(slots):a.set_material(i,canopy if slot=='Canopy' else load(B+'/Set/M_Runner_'+slot))
        assert E.save_loaded_asset(a,False)
    data=json.load(gzip.open(src/'Saddle.json.gz','rt'))
    sk=load('/Game/AetherMecha/Characters/Spyder/SK_Spyder')
    for typ,package in [('plain',B+'/Performance/A_Spyder_Saddle'),('chase',D+'/A_Spyder_SaddleBorder'),('lock',B+'/Edit/VisualRefinements/A_Spyder_SeesTheHorde')]:
        a=load(package);c=a.controller;c.open_bracket('Suspended cockpit seat and tracked eyeline',False)
        for bone,rows in data['tracks'].items():
            if typ=='lock' and bone in ('J_Bip_C_Chest','J_Bip_C_Head','J_Bip_C_Neck'):continue
            assert c.set_bone_track_keys(bone,[V(*r[:3]) for r in rows],[u.Quat(*r[3:7]) for r in rows],[V(*r[7:]) for r in rows],False)
        if typ=='chase':
            # Keep tension through each cut. Isolated breath peaks and glances play above that baseline.
            env=[(0,.86),(22,.92),(57,.83),(90,.97),(124,.90),(218,.85),(348,.96),(422,.86),(539,1.),(591,.90),(689,.96),(739,.89),(782,.94),(803,1.),(833,.87),(867,.99),(905,.91),(948,.96),(972,.90)]
            weights={'BRW_Sorrow':.79,'BRW_Surprised':.59,'EYE_Surprised':.94,'EYE_Spread':.34,'ALL_Surprised':.26,'MTH_Down':.50,'MTH_Sorrow':.29}
            for n,gain in weights.items():curve(a,sk,c,n,[(f,gain*k) for f,k in env])
            cues=load(D+'/A_Spyder_BorderFear')
            for v in 'AIUEO':
                name=next(k for k in sk.get_all_morph_target_names() if str(k).endswith('Fcl_MTH_'+v))
                ts,vs=u.AnimationLibrary.get_float_keys(cues,name);pts={}
                for f in range(0,VOICE-2,3):
                    breath=.5+.5*math.sin(f*.115+.55*math.sin(f*.027))
                    pts[f]=(.26+.16*breath if v=='A' else .075+.08*breath if v=='O' else 0.)
                # Close on consonants in the line. Open the jaw again on the last frightened breath.
                pts[VOICE-1]=0.
                for time,value in zip(ts,vs):
                    fr=round(time*24)-10
                    if 0<=fr<145:pts[VOICE+fr]=value
                for f in range(VOICE+145,973,2):pts[f]=(.15+.13*min(1,(f-VOICE-145)/7) if v=='A' else 0.)
                curve(a,sk,c,'MTH_'+v,sorted(pts.items()))
        c.close_bracket(False);assert E.save_loaded_asset(a,False)
def binding(seq,name):
    return next((b for b in seq.get_bindings() if str(b.get_display_name())==name and not b.get_parent().is_valid()),None)
def chs(b):return b.find_tracks_by_type(u.MovieScene3DTransformTrack)[0].get_sections()[0].get_all_channels()
def key(ch,f,v):ch.add_key(u.FrameNumber(f),float(v),interpolation=u.MovieSceneKeyInterpolation.LINEAR)
def fit_market_splashes(seq):
    for side in ('Port','Starboard'):
        footprints=[]
        for f in range(1,149):
            step=exchange_leg(f,side,145.)
            if step['swing']==0 and exchange_leg(f-1,side,145.)['swing']>0:
                footprints.append((f,*step['ankle'][:2]))
        for lane in range(3):
            ob=binding(seq,'Runner displaced water | '+side+' '+str(lane))
            if ob is None:
                continue
            channels=chs(ob)
            for c in channels:
                for k in list(c.get_keys()):
                    c.remove_key(k)
            track=ob.find_tracks_by_type(u.MovieSceneGeometryCacheTrack)[0]
            for section in list(track.get_sections()):
                track.remove_section(section)
            cache=load(B+'/Set/GC_Runner_Impact')
            for f,x,y in footprints[lane::3]:
                end=f+18
                section=track.add_section()
                section.set_range(f,end)
                params=section.params
                params.geometry_cache_asset=cache
                section.params=params
                for frame in (f-1,f,end-1):
                    for c,v in zip(channels[:6],(x,y,4.1,0.,0.,(f*51)%360)):
                        key(c,frame,v)
                for c in channels[6:9]:
                    for frame,value in ((f-1,.0001),(f,.84),(end-1,.84),(end,.0001)):
                        key(c,frame,value)

def fix_transforms(seq,chase,gait_only=False):
    shell=binding(seq,'Sump runner | isolated saddle' if chase else 'Spyder | clear the occupied crossing')
    if not shell:return
    labels={'Hull':shell}
    for side in ('Port','Starboard'):
        for part in ('Upper','Lower','Foot'):
            name='Sump runner | '+side+' '+part if chase else 'Skid | '+side+part
            b=binding(seq,name)
            if b:labels[(side,part)]=b
    for label,b in labels.items():
        ch=chs(b);frames=[k.get_time().frame_number.value for k in ch[0].get_keys()];prev=None
        if frames:
            frames=range(min(frames),max(frames)+1)
        for f in frames:
            index=f if chase else (min(f,149) if f<150 else 50+(f-150)%97);r=ride[index];x,y,z=r['center']
            if label=='Hull':
                if chase:
                    for channel,value in zip(ch[:5],(x,y,z,r['pitch'],r['bank'])):key(channel,f,value)
                else:
                    key(ch[2],f,exchange_height(f))
                continue
            side,part=label;leg=r['feet'][side] if chase else exchange_leg(f,side,exchange_height(f))
            a=leg[{'Upper':'hip','Lower':'knee','Foot':'ankle'}[part]]
            xyz=list(a)
            if part=='Foot':angles=[leg['toe'],0.,-math.degrees(leg['heading']) if chase else 0.]
            else:
                end=leg['knee' if part=='Upper' else 'ankle'];h=r['heading'] if chase else 0.;d=V(*[(a1-a0)/86 for a0,a1 in zip(a,end)])
                d=u.Rotator(yaw=math.degrees(h)).quaternion().rotate_vector(d);norm=math.sqrt(2*(1-d.z))
                rot=(u.Rotator(yaw=-math.degrees(h)).quaternion()*u.Quat(d.y/norm,-d.x/norm,0,norm/2)).rotator();angles=[rot.roll,rot.pitch,rot.yaw]
            angles=[(prev[i]+math.remainder(a-prev[i],360)) if prev else a for i,a in enumerate(angles)];prev=angles
            for c,val in zip(ch,xyz+angles):key(c,f,val)
    if not chase:
        fit_market_splashes(seq)
    if chase:
        # Rebuild both section timings and transform keys when cadence changes.
        for side in ('Port','Starboard'):
            hits=[f for f in range(1,len(ride)-1)
                  if ride[f-1]['feet'][side]['swing']>0 and ride[f]['feet'][side]['swing']==0]
            for lane in range(3):
                effect=binding(seq,'Runner displaced water | '+side+' | '+str(lane+1))
                if effect is None:
                    continue
                channels=chs(effect)
                for c in channels:
                    for k in list(c.get_keys()):c.remove_key(k)
                track=effect.find_tracks_by_type(u.MovieSceneGeometryCacheTrack)[0]
                for section in list(track.get_sections()):track.remove_section(section)
                for f in hits[lane::3]:
                    end=min(f+21,len(ride)-1)
                    section=track.add_section();section.set_range(f,end)
                    params=section.params;params.geometry_cache_asset=load(B+'/Set/GC_Runner_Impact');section.params=params
                    leg=ride[f]['feet'][side];x,y,_=leg['ankle']
                    for frame in (f-1,f,end-1):
                        for c,val in zip(channels[:6],(x,y,11.75,0.,0.,-math.degrees(leg['heading']))):key(c,frame,val)
                    for c in channels[6:9]:
                        for frame,val in ((f-1,.0001),(f,1.04),(end-1,1.04),(end,.0001)):key(c,frame,val)
        if gait_only:
            assert E.save_loaded_asset(seq,False)
            return
        for name,lo,hi in [('The pack is already on him',24,77),('Pressure on the controls',77,130),('Spyder commits',679,752),('Last switch | plea from the saddle',860,925)]:
            ch=chs(binding(seq,name))
            for f in [k.get_time().frame_number.value for k in ch[0].get_keys()]:
                r=ride[f];s=distance(f/24);z=r['center'][2]
                if lo==24:
                    eye,aim,roll=pursuit_camera(lo,f,r['center'])
                elif lo==77:eye,aim,roll=pursuit_camera(lo,f,r['center']);eye=(*eye[:2],eye[2]+16);aim=(*aim[:2],aim[2]+12)
                elif lo==679:
                    x,y,_=path(s+158,44);ax,ay,_=path(s-8,0);eye=(x,y,z+114);aim=(ax,ay,z+111);roll=.55
                else:
                    x,y,_=path(s+120-(f-lo)*.10,19);ax,ay,_=path(s-8,0);eye=(x,y,z+119);aim=(ax,ay,z+115);roll=0.
                rot=u.MathLibrary.find_look_at_rotation(V(*eye),V(*aim))
                for c,val in zip(ch,(*eye,roll,rot.pitch,rot.yaw)):key(c,f,val)
        audio=seq.find_tracks_by_type(u.MovieSceneAudioTrack)
        s=next(t for t in audio if str(t.get_display_name())=='09-B | Spyder at the junction').get_sections()[0];s.set_range(VOICE,VOICE+math.ceil(24*s.get_sound().duration))
        for tr in audio:
            if str(tr.get_display_name()) not in ('Alien World FX','Runner | wet skid and linkage','Aboms | approaching through the bypass'):continue
            c=next(ch for ch in tr.get_sections()[0].get_all_channels() if 'volume' in str(ch.get_name()).lower())
            for k in list(c.get_keys()):
                if 790<=k.get_time().frame_number.value<=976:c.remove_key(k)
        from border_pursuit import mix_under_speech
        mix_under_speech(seq)
    assert E.save_loaded_asset(seq,False)
def fit_active_exchange_takes(master):
    pending=[master]
    visited=set()
    fitted=[]
    while pending:
        sequence=pending.pop()
        path=sequence.get_path_name()
        if path in visited:
            continue
        visited.add(path)
        if binding(sequence,'Spyder | clear the occupied crossing'):
            fix_transforms(sequence,False)
            fitted.append(path)
        for track in sequence.get_tracks():
            if isinstance(track,u.MovieSceneSubTrack):
                pending.extend(section.get_sequence() for section in track.get_sections() if section.get_sequence())
    return fitted

def sequences():
    for lvl,names,chase in [(B+'/L_Ruby_PumpRun',['LS_Spyder_PumpRun'],True),
        (B+'/L_Reflux_PumpExchange',['LS_Reflux_HoldLine_Performance','LS_Reflux_HoldLine_Intercuts','LS_LockNine_MarketFlight','LS_LockNine_Standalone_Performance','LS_LockNine_ExchangeInserts'],False),
        ('/Game/AetherMecha/Cinematics/RefluxCity/SensualPrime/L_TheRuby_SensualPrime',['LS_Spyder_PumpRun_OnSet','LS_Reflux_HoldLine_Performance_OnSet','LS_Reflux_HoldLine_Intercuts_OnSet'],None)]:
        assert L.load_level(lvl)
        for name in names:fix_transforms(load(B+'/Edit/'+name),chase if chase is not None else 'PumpRun' in name)
        if lvl.endswith('L_Reflux_PumpExchange'):
            fit_active_exchange_takes(load(B+'/Edit/LS_LockNine_Standalone'))
            from relief_visual_refinements import runner_reaction
            rx=load(B+'/Edit/VisualRefinements/LS_Spyder')
            cb=next(b for b in rx.get_bindings() if b.find_tracks_by_type(u.MovieScene3DTransformTrack) and 'switchboard' in str(b.get_display_name()))
            channels=chs(cb)
            for f in range(66,110):
                eye,aim=runner_reaction(f);rot=u.MathLibrary.find_look_at_rotation(V(*eye),V(*aim))
                for channel,value in zip(channels,(*eye,0.,rot.pitch,rot.yaw)):key(channel,f,value)
            assert E.save_loaded_asset(rx,False)
        # Existing overrides may still refer to the legacy seat's slot order after FBX reimport.
        for a in A.get_all_level_actors():
            label=a.get_actor_label()
            if label in ('Console | amber reflection','Runner | instrument spill') or label.startswith(('Runner work lamp |','Runner | dipped work beam')):
                lamp=a.get_component_by_class(u.LightComponent);lamp.modify()
                lamp.set_editor_property('specular_scale',0. if label in ('Console | amber reflection','Runner | instrument spill') else .12)
                if label=='Console | amber reflection':lamp.set_intensity(83.)
            if a.get_actor_label() in ('Spyder | clear the occupied crossing','Sump runner | isolated saddle'):
                comp=a.static_mesh_component;comp.modify();comp.set_editor_property('override_materials',[])
        assert L.save_current_level()
def pickup_configs():
    for title,base,lo,hi in [('Market','MRQ_LockNine_Standalone1080',32,110),('Crossing','MRQ_LockNine1080',74,102)]:
        dest=B+'/Edit/MRQ_Runner'+title;cfg=load(dest) if E.does_asset_exist(dest) else E.duplicate_asset(B+'/Edit/'+base,dest)
        out=cfg.find_or_add_setting_by_class(u.MoviePipelineOutputSetting);out.use_custom_playback_range=True;out.custom_start_frame=lo;out.custom_end_frame=hi
        out.output_directory=u.DirectoryPath(str(src.parent/(title+'RunnerFrames')));assert E.save_loaded_asset(cfg,False)
if __name__=='__main__':assets();sequences();pickup_configs();print('WALKER OK')

