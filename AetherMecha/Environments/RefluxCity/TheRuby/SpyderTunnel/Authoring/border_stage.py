"""Restore the on-foot Underworks edit and its Stalker circulation. Share the junction assets with Pump Run."""
from pathlib import Path
import json,math,sys
import unreal as u
here=Path(__file__).resolve().parent;sys.path.insert(0,str(here))
import border_circulation as roots
source=here.parent/'Source'
B='/Game/AetherMecha/Cinematics/RefluxCity/SpyderTunnel';D=B+'/Border'
E=u.EditorAssetLibrary;T=u.AssetToolsHelpers.get_asset_tools();A=u.get_editor_subsystem(u.EditorActorSubsystem);L=u.get_editor_subsystem(u.LevelEditorSubsystem)
V=u.Vector;FIRST=1458
def load(p):
    o=E.load_asset(p);assert o,p;return o
def ingest(file,name):
    if E.does_asset_exist(D+'/'+name):return load(D+'/'+name)
    task=u.AssetImportTask();task.filename=str(source/file);task.destination_path=D;task.destination_name=name;task.automated=task.save=True;T.import_asset_tasks([task]);return load(D+'/'+name)
def curve(a,sk,c,suffix,values):
    name=next(n for n in sk.get_all_morph_target_names() if str(n).endswith('Fcl_'+suffix))
    ident=u.AnimationCurveIdentifier();ident.set_curve_identifier(name,u.RawCurveTrackTypes.RCT_FLOAT)
    if not u.AnimationLibrary.does_curve_exist(a,name,u.RawCurveTrackTypes.RCT_FLOAT):c.add_curve(ident,4,False)
    sk.skeleton.add_curve_meta_data(name);sk.skeleton.set_curve_meta_data_morph_target(name,True)
    assert c.set_curve_keys(ident,[u.RichCurveKey(time=f/24,value=v,interp_mode=u.RichCurveInterpMode.RCIM_LINEAR) for f,v in values],False)
def fear_take(part,sk):
    border=part=='Border';original=B+'/Performance/A_Spyder_'+('Recognition' if border else part);path=D+'/A_Spyder_'+part+'Fear'
    if E.does_asset_exist(path):return load(path)
    a=E.duplicate_asset(original,path);c=a.controller;c.open_bracket('Fear at the sluice',False)
    shapes={'BRW_Sorrow':.83,'BRW_Surprised':.42,'EYE_Surprised':.88,'EYE_Spread':.27,'MTH_Down':.48}
    points={'Search':[(0,.10),(150,.16),(353,.19),(408,.22),(450,.20),(461,.67),(493,.55)],
            'Backtrack':[(0,.55),(40,.36),(170,.30),(330,.44),(431,.66),(467,.96),(535,.64),(595,.81),(600,.77)],
            'Recognition':[(0,.78),(27,.96),(89,.73),(136,.88),(212,.72),(248,.98),(300,.88)],
            'Border':[(0,.87),(11,.98),(31,.88),(60,.72),(91,.89),(122,.68),(145,.93),(178,.61),(300,.59)]}[part]
    for n,m in shapes.items():curve(a,sk,c,n,[(f,v*m) for f,v in points])
    if border:
        cues=json.loads((source/'BorderCheck_Mouth.json').read_text())['mouthCues']
        poses={'A':(0,0,0,0,0),'X':(0,0,0,0,0),'B':(.16,.48,0,.16,0),'C':(.43,.09,0,.52,0),'D':(.86,0,0,.07,.05),'E':(.13,0,.05,0,.79),'F':(.09,0,.72,0,.17),'G':(.11,.32,0,.22,0),'H':(.27,.24,0,.13,0)}
        def sample(t,j):return next((poses[k['value']][j] for k in cues if k['start']<=t<k['end']),0.)
        for j,n in enumerate('AIUEO'):
            curve(a,sk,c,'MTH_'+n,[(f,sum(k*sample((f-10)/24+dt,j) for dt,k in [(-.024,.18),(.008,.64),(.036,.18)])) for f in range(181)]+[(300,0.)])
    c.close_bracket(False);assert E.save_loaded_asset(a,False);return a
def material():
    path=D+'/M_BorderCheck_Enamel'
    if E.does_asset_exist(path):return load(path)
    tex=ingest('T_BorderCheck_Enamel.png','T_BorderCheck_Enamel')
    m=T.create_asset('M_BorderCheck_Enamel',D,u.Material,u.MaterialFactoryNew());M=u.MaterialEditingLibrary;P=u.MaterialProperty
    def node(k,**kw):
        n=M.create_material_expression(m,k)
        for a,b in kw.items():n.set_editor_property(a,b)
        return n
    def custom(code,pins,size):
        ins=[]
        for k in pins:
            b=u.CustomInput();b.set_editor_property('input_name',k);ins.append(b)
        n=node(u.MaterialExpressionCustom,inputs=ins,code=code,output_type=getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+str(size)))
        for k,v in pins.items():assert M.connect_material_expressions(v,'',n,k)
        return n
    def wire(n,p):assert M.connect_material_property(n,'',p)
    uv=custom('return saturate(float2(.5+(W.y-C.y)/152.,.5-(W.z-C.z)/59.2));',{'W':node(u.MaterialExpressionWorldPosition),'C':node(u.MaterialExpressionObjectPositionWS)},2)
    t=node(u.MaterialExpressionTextureSample,texture=tex);assert M.connect_material_expressions(uv,'',t,'UVs')
    wire(t,P.MP_BASE_COLOR)
    clock=node(u.MaterialExpressionCollectionParameter,collection=roots.clock(),parameter_name='Seconds')
    wire(custom('float hot=smoothstep(.12,.56,T.r); float lume=1.84+.045*sin(S*12.7);return T.rgb*(.029+hot*lume);',{'T':t,'S':clock},3),P.MP_EMISSIVE_COLOR)
    wire(node(u.MaterialExpressionConstant,r=.42),P.MP_ROUGHNESS);wire(node(u.MaterialExpressionConstant,r=.28),P.MP_METALLIC)
    M.recompile_material(m);assert E.save_loaded_asset(m,False);return m

def install(onset=False):
    mp=('/Game/AetherMecha/Cinematics/RefluxCity/SensualPrime/L_TheRuby_SensualPrime' if onset else B+'/L_Ruby_Underworks')
    assert L.load_level(mp);E.make_directory(D);world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
    seq=load(B+'/Edit/LS_Spyder_Underworks'+('_OnSet' if onset else ''));seq.modify();end=FIRST
    tag='SpyderUnderworksOnSet' if onset else 'SpyderSump'
    actors={o.get_actor_label():o for o in A.get_all_level_actors() if tag in map(str,o.tags)}
    spy=actors['Spyder | nanobot researcher'];sk=spy.skeletal_mesh_component.skeletal_mesh_asset
    roots.stage(seq,actors,end)
    sb=next(b for b in seq.get_possessables() if str(b.get_display_name())==spy.get_actor_label())
    animtrack=sb.find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack)[0]
    for sec in animtrack.get_sections():
        if sec.get_start_frame()>=FIRST:continue
        p=sec.params;part=p.animation.get_name().removeprefix('A_Spyder_').removesuffix('Fear')
        bounds=(sec.get_start_frame(),sec.get_end_frame());p.animation=fear_take(part,sk);sec.params=p;sec.set_range(*bounds)
    if not onset:
        # Clear the former on-foot border pickup, including its lights and sound.
        # The chase has its own separately bound sign and voice.
        for tr in list(seq.get_tracks()):
            if str(tr.get_display_name()).startswith(('Border check |','Border light falls')):seq.remove_track(tr)
        for bind in list(seq.get_bindings()):
            if str(bind.get_display_name()).startswith('09-B |'):
                for child in list(bind.get_child_possessables()):child.remove()
                bind.remove()
        for ob in actors.values():
            if 'BorderPickup' in map(str,ob.tags):A.destroy_actor(ob)
        for tr in list(seq.get_tracks())+[track for b in seq.get_bindings() for track in b.get_tracks()]:
            for sec in list(tr.get_sections()):
                if sec.has_start_frame() and sec.get_start_frame()>=FIRST:tr.remove_section(sec);continue
                if sec.has_end_frame() and sec.get_end_frame()>FIRST:
                    for ch in sec.get_all_channels():
                        for k in list(ch.get_keys()):
                            if k.get_time().frame_number.value>=FIRST:ch.remove_key(k)
                    sec.set_end_frame(FIRST)
        for i,mark in reversed(list(enumerate(seq.get_marked_frames()))):
            if str(mark.label) in ('Border check','Spyder sees Reflux City'):seq.delete_marked_frame(i)
    seq.set_playback_end(FIRST);seq.set_work_range_end(FIRST/24)
    assert E.save_loaded_asset(seq,False);assert L.save_current_level()
if __name__=='__main__':
    install();install(True);print('WALKER OK')
