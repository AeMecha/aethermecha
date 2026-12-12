"""Rebuild the platform door pairs and move the loader's complete performance left."""
from pathlib import Path
import unreal as u

base='/Game/AetherMecha/Environments/RefluxCity/OpeningDream'
prior=base+'/CloudUpdraft'
target=base+'/PlatformDoors'
local=Path(__file__).resolve().parents[2]/'Source/PlatformDoors'
out=Path('/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/PlatformDoors')
out.mkdir(parents=True,exist_ok=True)
E=u.EditorAssetLibrary
E.make_directory(target)
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
tools=u.AssetToolsHelpers.get_asset_tools()
v=u.Vector
def save(obj):assert E.save_loaded_asset(obj,False),obj.get_path_name()
def xf(b):return next(t for t in b.get_tracks() if isinstance(t,u.MovieScene3DTransformTrack)).get_sections()[0].get_all_channels()
oldmap=prior+'/L_OpeningDream_CloudUpdraft'
newmap=target+'/L_OpeningDream_PlatformDoors'
newseq=target+'/LS_OpeningDream_PlatformDoors'
assert level.load_level(oldmap)
source=u.load_asset(prior+'/LS_OpeningDream_CloudUpdraft')
world=editor.get_editor_world()
oldactors={a.get_name():a for a in actors.get_all_level_actors()}
positions={n:a.get_actor_location() for n,a in oldactors.items()}
original_bindings={}
identity={}
for b in source.get_bindings():
    if b.get_parent().is_valid():continue
    obs=source.locate_bound_objects(b,world)
    if len(obs)==1 and isinstance(obs[0],u.Actor):
        name=obs[0].get_name()
        identity[b.get_id().export_text()]=name
        original_bindings[name]=b
if not E.does_asset_exist(newmap):
    assert u.EditorLoadingAndSavingUtils.save_map(world,newmap)
assert level.load_level(newmap)
world=editor.get_editor_world()
by_name={a.get_name():a for a in actors.get_all_level_actors()}
by_label={a.get_actor_label():a for a in by_name.values()}
seq=u.load_asset(newseq) if E.does_asset_exist(newseq) else E.duplicate_asset(source.get_path_name(),newseq)
cuts=[s for t in seq.get_tracks() if isinstance(t,u.MovieSceneCameraCutTrack) for s in t.get_sections()]
for b in list(seq.get_bindings()):
    if b.get_parent().is_valid() or seq.locate_bound_objects(b,world):continue
    actor=by_name[identity[b.get_id().export_text()]]
    fresh=seq.add_possessable(actor)
    affected=[s for s in cuts if s.get_camera_binding_id().export_text()==seq.get_binding_id(b).export_text()]
    b.move_binding_contents(fresh)
    for s in affected:s.set_camera_binding_id(seq.get_binding_id(fresh))
    b.remove()
bindings={}
for b in seq.get_bindings():
    if not b.get_parent().is_valid():
        obs=seq.locate_bound_objects(b,world)
        if len(obs)==1:bindings[obs[0].get_name()]=b
by_label['Opening Dream | master sequence'].set_sequence(seq)

# A thin, blue-grey laminated pane. The brighter reflection at glancing angles
# makes the glass legible against the metal car even in the dark platform shot.
lib=u.MaterialEditingLibrary
def material(glass):
    name='M_LaminatedDoorGlass' if glass else 'M_DoorCeramicMark'
    if E.does_asset_exist(target+'/'+name):return u.load_asset(target+'/'+name)
    m=tools.create_asset(name,target,u.Material,u.MaterialFactoryNew())
    def scalar(x,pin):
        n=lib.create_material_expression(m,u.MaterialExpressionConstant);n.r=x
        assert lib.connect_material_property(n,'',pin)
    def color(rgb,pin):
        n=lib.create_material_expression(m,u.MaterialExpressionConstant3Vector)
        n.constant=u.LinearColor(*rgb,1);assert lib.connect_material_property(n,'',pin)
    props=u.MaterialProperty
    color((.115,.218,.244) if glass else (.40,.49,.44),props.MP_BASE_COLOR)
    scalar(.105 if glass else .42,props.MP_ROUGHNESS)
    if glass:
        m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
        m.set_editor_property('two_sided',True)
        m.set_editor_property('translucency_lighting_mode',u.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
        scalar(.55,props.MP_SPECULAR)
        f=lib.create_material_expression(m,u.MaterialExpressionFresnel)
        f.set_editor_property('exponent',2.6);f.set_editor_property('base_reflect_fraction',.035)
        lerp=lib.create_material_expression(m,u.MaterialExpressionLinearInterpolate)
        lerp.set_editor_property('const_a',.24);lerp.set_editor_property('const_b',.70)
        assert lib.connect_material_expressions(f,'',lerp,'Alpha')
        assert lib.connect_material_property(lerp,'',props.MP_OPACITY)
        color((.055,.102,.126),props.MP_EMISSIVE_COLOR)
    lib.layout_material_expressions(m);lib.recompile_material(m);save(m)
    return m
car=by_label['Kiln Gate local'];body=car.static_mesh_component
oldmesh=u.load_asset(base+'/District/SM_Fleet_Local')
mapped={str(s.get_editor_property('imported_material_slot_name')):s.material_interface for s in oldmesh.static_materials}
if body.static_mesh==oldmesh:
    for i,s in enumerate(oldmesh.static_materials):
        mapped[str(s.get_editor_property('imported_material_slot_name'))]=body.get_material(i)
mapped.update(DoorGlass=material(True),DoorMark=material(False))
u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
def load_mesh(name):
    path=target+'/'+name
    if not E.does_asset_exist(path):
        task=u.AssetImportTask();task.filename=str(local/(name+'.fbx'));task.destination_path=target;task.destination_name=name
        task.automated=True;task.save=True
        opt=u.FbxImportUI()
        for k,val in dict(automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH,import_mesh=True,import_as_skeletal=False,import_materials=False,import_textures=False).items():opt.set_editor_property(k,val)
        data=opt.static_mesh_import_data;data.set_editor_property('auto_generate_collision',False);data.set_editor_property('generate_lightmap_u_vs',False)
        data.set_editor_property('normal_import_method',u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
        task.options=opt;tools.import_asset_tasks([task])
    mesh=u.load_asset(path);assert mesh,name
    slots=list(mesh.static_materials)
    for i,slot in enumerate(slots):
        n=str(slot.get_editor_property('imported_material_slot_name'))
        mat=mapped.get(n) or u.load_asset(base+'/Materials/M_'+n)
        assert mat,(mesh,n)
        slot.material_interface=mat;slots[i]=slot
    mesh.static_materials=slots;save(mesh)
    return mesh
def assign(comp,name):
    comp.set_static_mesh(load_mesh(name))
    comp.set_editor_property('override_materials',[])
assign(body,'SM_KilnVestibuleCar')
snap=u.AttachmentRule.SNAP_TO_TARGET
def mount(actor,point):
    actor.root_component.set_mobility(u.ComponentMobility.MOVABLE)
    actor.attach_to_component(body,'',snap,snap,snap,False)
    actor.root_component.set_relative_location(point,False,False)
def actor_for_casings():
    label='Kiln Gate local | vestibule casings'
    a=by_label.get(label) or actors.spawn_actor_from_class(u.StaticMeshActor,car.get_actor_location())
    a.set_actor_label(label);a.set_folder_path('Transit/Boarding doors');a.set_actor_enable_collision(False)
    return a
casings=actor_for_casings();mount(casings,v());assign(casings.static_mesh_component,'SM_KilnDoorCasings')
door_actors=sorted([a for a in by_name.values() if 'vestibule leaves' in a.get_actor_label() or a.get_actor_label() in ('Kiln Gate local | left boarding leaves','Kiln Gate local | right boarding leaves')],key=lambda a:a.get_name())
assert len(door_actors)==2
for actor,sign,side in zip(door_actors,[-1,1],['Left','Right']):
    label='Kiln Gate local | '+side.lower()+' boarding leaves'
    actor.set_actor_label(label);actor.set_folder_path('Transit/Boarding doors')
    assign(actor.static_mesh_component,'SM_KilnDoor'+side);mount(actor,v(sign*41.7,-124.7,0))
    b=bindings.get(actor.get_name()) or seq.add_possessable(actor)
    b.set_display_name(label)
    for tr in list(b.get_tracks()):
        if isinstance(tr,u.MovieScene3DTransformTrack):b.remove_track(tr)
    sec=b.add_track(u.MovieScene3DTransformTrack).add_section();sec.set_range(0,1992)
    cc=sec.get_all_channels()
    for c,x in zip(cc,[sign*41.7,-124.7,0,0,0,0,1,1,1]):c.set_default(x)
    def smooth(t):
        t=min(1.,max(0.,t));return t*t*(3-2*t)
    for frame in [0,*range(1056,1148),1992]:
        t=frame/24;open_amt=smooth((t-44.)/.85)*(1-smooth((t-46.85)/.90))
        cc[0].add_key(u.FrameNumber(frame),sign*(41.7+86.*open_amt),interpolation=u.MovieSceneKeyInterpolation.LINEAR)

# All independent members of this rig have baked world-space translation tracks.
# Move the cameras and their local portrait lights with it; leave the deck fixed.
mech_cams={s.get_camera_binding_id().export_text() for s in cuts if 696<=s.get_start_frame()<966}
shift=-185.
nrig=0
for name,b in bindings.items():
    a=by_name[name];label=a.get_actor_label()
    is_rig=label.startswith('Lantern loader |') and label!='Lantern loader | Stairs' and not a.get_attach_parent_actor()
    if not is_rig and seq.get_binding_id(b).export_text() not in mech_cams:continue
    s=xf(original_bindings[name])[0];dest=xf(b)[0]
    oldkeys=s.get_keys();newkeys=dest.get_keys()
    assert len(oldkeys)==len(newkeys) and oldkeys,label
    for fr,to in zip(oldkeys,newkeys):
        to.set_value(fr.get_value()+shift)
    a.set_actor_location(positions[name]+v(shift,0,0),False,False)
    nrig+=int(is_rig)
assert nrig>=38,nrig
for label in ['Canopy gallery · reflection on the visor','Lantern bay | gallery sidelight','Lantern bay | reflected station light','Lantern bay | pipe inspection light','Lantern bay | drifting shaft air']:
    a=by_label[label];a.set_actor_location(positions[a.get_name()]+v(shift,0,0),False,False)
assert level.save_current_level();save(seq)
assert len(cuts)==20 and all(seq.locate_bound_objects(b,world) for b in seq.get_bindings())
ed=u.LevelSequenceEditorBlueprintLibrary
assert ed.open_level_sequence(seq)
for frame,width in [(1031,83.4),(1086,255.4),(1123,255.4),(1155,83.4),(1244,83.4)]:
    ed.set_current_time(frame)
    p=car.get_actor_location();q=[a.get_actor_location()-p for a in door_actors]
    assert all(abs(pt.y+124.7)<.1 for pt in q) and abs(q[0].x+q[1].x)<.1 and abs(q[1].x-q[0].x-width)<.11,(frame,q)
ed.close_level_sequence()
for label,lo,hi in [('Platform',1080,1284),('Loader',696,966),('Approach',966,1080),('Descent',504,696),('Reveal',1284,1848)]:
    path=target+'/MRQ_'+label
    cfg=u.load_asset(path) if E.does_asset_exist(path) else E.duplicate_asset(prior+'/MRQ_Open',path)
    settings=cfg.find_setting_by_class(u.MoviePipelineOutputSetting)
    settings.custom_start_frame=lo;settings.custom_end_frame=hi;settings.output_directory=u.DirectoryPath(str(out/'Master'))
    save(cfg)
print('PLATFORM REFIT VERIFIED',len(cuts),'cuts',nrig,'translated mech elements, both leaves track the car')
