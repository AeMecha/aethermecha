from pathlib import Path
import json,gzip,math,unreal as u
from walker_materials import build,B,E,tools
s=Path(__file__).resolve().parents[1]/'Source';d=s/'Walker';build()
u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
for path in [*sorted(d.glob('*.fbx')),*(s/('SM_KG_'+n+'.fbx') for n in ('LanternTenements','LiftCloister','KilnArchive'))]:
    town=path.parent==s
    folder=B+'/District'+('' if town else '/LanternBay')
    task=u.AssetImportTask();task.filename=str(path);task.destination_path=folder;task.destination_name=path.stem;task.automated=True;task.save=True;task.replace_existing=True;task.replace_existing_settings=True
    ui=u.FbxImportUI()
    for k,v in dict(automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH,import_mesh=True,import_as_skeletal=False,import_materials=False,import_textures=False).items():ui.set_editor_property(k,v)
    data=ui.static_mesh_import_data;data.set_editor_property('generate_lightmap_u_vs',False);data.set_editor_property('auto_generate_collision',False);data.set_editor_property('normal_import_method',u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
    task.options=ui;tools.import_asset_tasks([task]);m=E.load_asset(folder+'/'+path.stem);slots=m.static_materials
    for i,slot in enumerate(slots):
        n=str(slot.get_editor_property('imported_material_slot_name'))
        if not town:n={'TrainLivery':'LoaderArmor','Enamel':'Ochre','CabGlass':'LoaderGlass'}.get(n,n)
        pre='MI_' if n in ('RoomGlass','SleepGlass','ShopGlass') else 'M_';p=B+'/Materials/'+pre+n
        mat=E.load_asset(p if E.does_asset_exist(p) else '/Game/AetherMecha/Environments/RefluxCity/DreamsTunnel/Materials/M_DT_'+n)
        assert mat,(path,n);slot.material_interface=mat;slots[i]=slot
    m.static_materials=slots;assert E.save_loaded_asset(m,False)
from walker_cues import CUES
for name,_,first,last,_offset in CUES:
    task=u.AssetImportTask();task.filename=str(d/(name+'.wav'));task.destination_path=B+'/Audio';task.destination_name=name
    task.automated=True;task.save=True;task.replace_existing=True;tools.import_asset_tasks([task])
    wave=E.load_asset(B+'/Audio/'+name)
    assert wave and abs(wave.duration-(last-first)/24)<.001,name
folder=B+'/Performance';name='A_LanternSeatedControls';mesh=E.load_asset('/Game/AetherMecha/Characters/TheRuby/AnimeCast/Miners/SK_Ruby_Miner_Tomas')
fac=u.AnimSequenceFactory();fac.target_skeleton=mesh.skeleton
clip=E.load_asset(folder+'/'+name) if E.does_asset_exist(folder+'/'+name) else tools.create_asset(name,folder,u.AnimSequence,fac)
pose=json.loads((s/'Platform_miner_pose.json').read_text())
with gzip.open(d/'SeatedControls.json.gz','rt') as f:tracks=json.load(f)
c=clip.controller;c.open_bracket('Thumb-operated canopy seal',False);c.remove_all_bone_tracks(False);c.set_frame_rate(u.FrameRate(6,1),False);c.set_frame_rate(u.FrameRate(24,1),False);c.set_number_of_frames(u.FrameNumber(336),False)
for n,rows in tracks.items():
    if all(max(abs(a-b) for a,b in zip(r,rows[0]))<1e-7 for r in rows):rows=rows[:1]
    c.add_bone_curve(n,False)
    assert c.set_bone_track_keys(n,[u.Vector(*r[:3]) for r in rows],[u.Quat(*r[3:]) for r in rows],[u.Vector(*pose[n][4])]*len(rows),False)
c.close_bracket(False);assert E.save_loaded_asset(clip,False)
# Re-evaluate the existing contact-preserving animation, including its blink and hair cues.
from cloud_performance import follow_shuttle,settle_fringe
S=s;anim=E.load_asset(folder+'/A_Jay_Above_Reflux_FirstLight');c=anim.controller;c.open_bracket('Jay discovers the service loader, then the cavern',False)
code=Path(__file__).with_name('dream_assets.py').read_text()
code=code[code.index("with gzip.open(S/'Jay_opening_motion.json.gz'"):code.index('names=list(map(str,sk.get_all_morph_target_names()))')].replace(' c.add_bone_curve(n,False)','')
exec(code);c.close_bracket(False);assert E.save_loaded_asset(anim,False)
print('LANTERN_ASSETS_READY')

