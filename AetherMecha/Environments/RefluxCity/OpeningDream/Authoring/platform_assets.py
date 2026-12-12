"""Write the supported platform performances and the revised score into project-local assets."""
from pathlib import Path
import json,gzip,unreal as u
s=Path(__file__).resolve().parents[1]/'Source';base='/Game/AetherMecha/Environments/RefluxCity/OpeningDream'
E=u.EditorAssetLibrary;tools=u.AssetToolsHelpers.get_asset_tools()
for name in ('Harlan','Ivo','Tomas','Commuter','Operator'):
    meshpath=('/Game/AetherMecha/Characters/TheRuby/AnimeCast/VRoid/Sample4/SK_Sample4' if name=='Commuter' else '/Game/AetherMecha/Characters/TheRuby/AnimeCast/Miners/SK_Ruby_Miner_'+('Tomas' if name=='Operator' else name))
    mesh=u.load_asset(meshpath);factory=u.AnimSequenceFactory();factory.target_skeleton=mesh.skeleton
    folder=base+'/Performance';take='A_PlatformWait_'+name
    clip=E.load_asset(folder+'/'+take) if E.does_asset_exist(folder+'/'+take) else tools.create_asset(take,folder,u.AnimSequence,factory)
    with gzip.open(s/('PlatformWait_'+name+'.json.gz'),'rt') as f:tracks=json.load(f)
    c=clip.controller;c.open_bracket('Platform waiting performance',False);c.remove_all_bone_tracks(False)
    c.set_frame_rate(u.FrameRate(6,1),False);c.set_frame_rate(u.FrameRate(24,1),False);c.set_number_of_frames(u.FrameNumber(192),False)
    pose=json.loads((s/('Platform_'+('patron' if name=='Commuter' else 'miner')+'_pose.json')).read_text())
    for n,rows in tracks.items():
        vals=rows if any(any(abs(a-b)>1e-6 for a,b in zip(row,rows[0])) for row in rows[1:]) else rows[:1]
        c.add_bone_curve(n,False)
        # Preserve the FBX scale carrier on the VRoid skeleton.
        scale=u.Vector(*pose[n][4])
        assert c.set_bone_track_keys(n,[u.Vector(*row[:3]) for row in vals],[u.Quat(*row[3:]) for row in vals],[scale]*len(vals),False),n
    c.close_bracket(False);assert E.save_loaded_asset(clip,False)
task=u.AssetImportTask();task.filename=str(s/'SW_ReturningGaze_Score.wav');task.destination_path=base+'/Audio';task.automated=True;task.save=True;task.replace_existing=True
tools.import_asset_tasks([task]);assert len(task.imported_object_paths)==1
print('PLATFORM_WAITS_AND_SCORE_READY')
