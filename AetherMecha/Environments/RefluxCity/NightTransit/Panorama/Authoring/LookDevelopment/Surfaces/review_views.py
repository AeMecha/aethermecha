"""Build matching inspection sequences. Only these separate review sequences override the camera."""
from pathlib import Path
import sys
import unreal as u
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build_looks as b

BASE=b.D+'/B_Ethereal_Refined'
FOLDER=b.D+'/SurfaceBenchmark'
SOURCE='06 / beyond the upper line'
VIEWS={'Tower':((25150,2250,3150),(27850,5300,2520)),
       'Warehouse':((12500,-1220,2370),(14300,2700,1250)),
       'Tram':((13680,-1550,535),(14440,0,213))}


def constant(channel, value):
    for key in channel.get_keys():
        channel.remove_key(key)
    channel.set_default(value)


def fix(seq):
    assert u.LevelSequenceEditorBlueprintLibrary.open_level_sequence(seq)
    u.get_editor_subsystem(u.LevelSequenceEditorSubsystem).fix_actor_references()
    world=b.EDITOR.get_editor_world()
    assert all(seq.locate_bound_objects(binding,world) for binding in seq.get_bindings() if not binding.get_parent().is_valid())
    u.LevelSequenceEditorBlueprintLibrary.close_level_sequence()


def make(folder, mapname, seqname, prefix):
    assert b.LEVEL.load_level(folder+'/'+mapname)
    for name,(p,t) in VIEWS.items():
        seq=b.dup(folder+'/'+seqname,FOLDER+'/Review/LS_'+prefix+name)
        fix(seq)
        camera=next(i for i in seq.get_bindings() if str(i.get_display_name())==SOURCE)
        rot=u.MathLibrary.find_look_at_rotation(b.V(*p),b.V(*t))
        tr=camera.find_tracks_by_type(u.MovieScene3DTransformTrack)[0]
        for ch,val in zip(tr.get_sections()[0].get_all_channels(),(*p,rot.roll,rot.pitch,rot.yaw)):
            constant(ch,val)
        focus=next(i for i in seq.get_bindings() if i.get_parent()==camera)
        for tr in focus.find_tracks_by_type(u.MovieSceneFloatTrack):
            if str(tr.get_display_name())=='ManualFocusDistance':
                constant(tr.get_sections()[0].get_all_channels()[0],(b.V(*p)-b.V(*t)).length())
        b.save(seq)
    for view in [*VIEWS,'Wide','Buffers']:
        preset=b.dup(BASE+'/MRQ_Refined',FOLDER+'/Review/MRQ_'+prefix+view)
        dest=preset.find_setting_by_class(u.MoviePipelineOutputSetting)
        dest.output_directory=u.DirectoryPath('{project_dir}/Saved/MovieRenders/SurfaceBenchmark/'+prefix+view)
        if view=='Buffers':
            dest.output_resolution=u.IntPoint(1280,720)
            dest.file_name_format='{render_pass}.{frame_number}'
            aa=preset.find_setting_by_class(u.MoviePipelineAntiAliasingSetting)
            aa.temporal_sample_count=1
            dest.custom_start_frame=407
            deferred=preset.find_setting_by_class(u.MoviePipelineDeferredPassBase)
            passes=[]
            for key in ('BaseColor','WorldNormal','Roughness','Metallic'):
                output=u.MoviePipelinePostProcessPass()
                output.enabled=True
                output.material=u.load_asset('/Engine/BufferVisualization/'+key)
                passes.append(output)
            deferred.additional_post_process_materials=passes
        b.save(preset)


if __name__=='__main__':
    make(BASE,'L_Refined','LS_Refined','Before')
    print('BEFORE_VIEWS_SAVED')
