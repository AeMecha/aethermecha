import unreal as u
from pathlib import Path
B='/Game/AetherMecha/Environments/RefluxCity/OpeningDream'
F=B+'/PortraitReview'; E=u.EditorAssetLibrary
ROOT=Path('/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/SkinEyeReview')
E.make_directory(F)
for subject,first,last in [('Jay',360,392),('Lhaeira',1896,1936)]:
    for state in ('Before','After'):
        path=F+'/MRQ_'+subject+state
        p=u.load_asset(path) if E.does_asset_exist(path) else E.duplicate_asset(B+'/Grooms/MRQ_Closing',path)
        o=p.find_setting_by_class(u.MoviePipelineOutputSetting)
        o.custom_start_frame=first;o.custom_end_frame=last
        o.output_directory=u.DirectoryPath(str(ROOT/'Frames'/(subject+state)))
        assert E.save_loaded_asset(p,False)
print('PORTRAIT PRESETS READY')
