"""Keep the original woodland render profile and coastal optics in the same edit."""
from pathlib import Path
import sys,os
import unreal as u
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build_assets import B,E,load,save
from geography import N,ROOT,mark
mode=os.environ.get('CREDITS_MODE','Final')
folder=B+'/Performance/RenderJobs';E.make_directory(folder)
sheet=[]
plan=[('Woodland',0,18),('Treeline',72,94),('Shore',18,72),('SungTide',94,137),('Wash',137,141),('Sea',141,178),('Float',178,217),('Headland',217,266),('Offshore',266,293),('Meadow',293,None)]
for name,t,z in plan:
    woodland=name in ('Woodland','Treeline')
    src=B.rsplit('/',1)[0]+'/Performance/MRQ_Nightwood1080' if woodland else B+'/Performance/MRQ_Tide'+mode
    dest=folder+'/'+name+mode
    cfg=load(dest) if E.does_asset_exist(dest) else E.duplicate_asset(src,dest)
    o=cfg.find_or_add_setting_by_class(u.MoviePipelineOutputSetting)
    w=1920 if mode=='Final' else 1280;o.output_resolution=u.IntPoint(w,round(w*27/64))
    o.output_directory=u.DirectoryPath(str(ROOT/('Frames'+mode)));o.file_name_format='{frame_number}';o.zero_pad_frame_numbers=6
    o.output_frame_step=1 if mode=='Final' else 131
    start=mark(t) if t else 0;end=mark(z) if z is not None else N
    o.use_custom_playback_range=True;o.custom_start_frame=start;o.custom_end_frame=end
    if mode=='Final':
        # Spatial supersampling and TAA retain a single instant of performance
        # for the groom cache and the short, asymmetrical lightning keys.
        aa=cfg.find_or_add_setting_by_class(u.MoviePipelineAntiAliasingSetting)
        aa.spatial_sample_count=2;aa.temporal_sample_count=1
        aa.engine_warm_up_count=24;aa.render_warm_up_count=12
        cv=cfg.find_or_add_setting_by_class(u.MoviePipelineConsoleVariableSetting)
        for key,val in {'r.ScreenPercentage':100,'r.Shadow.MaxResolution':4096,'r.ShadowQuality':5,
                        'r.SSS.HalfRes':0,'r.SSS.SampleSet':2,'r.SSS.Quality':1,
                        'r.MaxAnisotropy':16,'r.AmbientOcclusionLevels':3,
                        'r.HairStrands.Visibility.MSAA.MeanSamplePerPixel':.85}.items():
            cv.add_or_update_console_variable(key,float(val))
    if name=='Wash':
        # This four-second insert looks straight down at the foam. The singer is out of frame.
        cfg.find_or_add_setting_by_class(u.MoviePipelineConsoleVariableSetting).add_or_update_console_variable('r.HairStrands.Strands',0.)
    save(cfg)
    level='L_Nightwood_OriginalGlade' if woodland else 'L_Nightwood_TidalReach'
    seq='LS_TheDoor_OriginalGlade' if woodland else 'LS_TheDoor_Ending'
    sheet.append(f'{name} {start} {end} {level} {seq} {name}{mode}')
Path(os.environ['CREDITS_WORK'],'reels').write_text('\n'.join(sheet)+'\n')
print('REELS_READY')
