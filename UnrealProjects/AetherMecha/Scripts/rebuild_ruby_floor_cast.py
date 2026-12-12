"""Rebuild the women's crowd meshes and fit their dance clips in The Ruby.

Run with Unreal's Python editor or commandlet. Authoring data and immutable source
meshes live alongside the four stage performers in the ProjectionAnatomy art directory.
"""
import json
import sys
from pathlib import Path
import unreal as ue

scripts = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()))/'Scripts'
sys.path.insert(0,str(scripts))
from rebuild_ruby_projection import ART, prepare, commit_surface, source_mount, cervical_tracks

CAST_DIR = '/Game/AetherMecha/Characters/TheRuby/AnimeCast/'
CLIP_DIR = CAST_DIR+'FloorDances/'
LEVEL = '/Game/AetherMecha/Environments/RefluxCity/TheRuby/L_RefluxCity_TheRuby'


def make_clip(label,recipe):
    assets = ue.EditorAssetLibrary
    source = ue.load_asset(recipe['source'])
    path = CLIP_DIR+label
    target = ue.load_asset(path) if assets.does_asset_exist(path) else assets.duplicate_asset(recipe['source'],path)
    if not source or not target or target==source:
        raise RuntimeError('Missing source or private dance for '+label)
    samples = source.get_editor_property('data_model_interface').get_number_of_keys()
    opts = ue.AnimPoseEvaluationOptions()
    opts.set_editor_property('should_retarget',False)
    poses = [source.get_anim_pose_at_time(source.get_play_length()*i/(samples-1),opts) for i in range(samples)]
    tracks = cervical_tracks(poses,recipe)
    controller = target.get_editor_property('controller')
    controller.open_bracket('Fit chin position through the dance',False)
    try:
        for track in tracks:
            if not controller.set_bone_track_keys(*track,False):
                raise RuntimeError('Unable to author '+label)
    finally:
        controller.close_bracket(False)
    if not assets.save_loaded_asset(target,False):
        raise RuntimeError('Unable to save '+label)
    return target


def rebuild():
    settings = json.loads((ART/'floor_performers.json').read_text())
    recipes = json.loads((ART/'floor_neck_tracks.json').read_text())
    level = ue.get_editor_subsystem(ue.LevelEditorSubsystem)
    if not level.load_level(LEVEL):
        raise RuntimeError('Unable to open The Ruby')
    actors = ue.get_editor_subsystem(ue.EditorActorSubsystem).get_all_level_actors()
    conductor = next(a for a in actors if a.get_actor_label()=='House choreography - soundtrack beat grid')
    parts = list(conductor.get_editor_property('cast'))
    clips = {(r['wardrobe'],r['source']):label for label,r in recipes.items()}
    assignments = []
    for i,part in enumerate(parts):
        actor = part.get_editor_property('performer')
        comp = actor.skeletal_mesh_component
        mesh = comp.skeletal_mesh_asset
        name = mesh.get_name().removeprefix('SK_Ruby_')
        if name not in settings or mesh.get_path_name().split('.')[0]!=CAST_DIR+'SK_Ruby_'+name:
            continue
        old = part.get_editor_property('loop')
        old_path = old.get_path_name().split('.')[0]
        source = recipes[old.get_name()]['source'] if old_path.startswith(CLIP_DIR) else old_path
        assignments.append((i,actor,comp,clips[settings[name]['wardrobe_block'],source]))
    if not assignments:
        raise ValueError('No crowd performers matched in The Ruby')
    with source_mount():
        changes = [prepare(n,settings[n],'SK_Ruby_'+n,CAST_DIR,False) for n in settings]
        editor = ue.get_editor_subsystem(ue.SkeletalMeshEditorSubsystem)
        for name,source,dst,mesh in changes:
            count = editor.get_lod_count(source)
            commit_surface(mesh,dst)
            if count>1 and not editor.regenerate_lod(dst,count,True,False):
                raise RuntimeError('Could not regenerate LODs for '+name)
            if editor.get_lod_count(dst)!=count or not ue.EditorAssetLibrary.save_loaded_asset(dst,False):
                raise RuntimeError('Could not save '+name)
            ue.log('Crowd mesh saved '+name)
    targets = {n:make_clip(n,r) for n,r in recipes.items()}
    updates = [(i,a,c,label) for i,a,c,label in assignments
               if parts[i].get_editor_property('loop')!=targets[label]]
    if updates:
        conductor.modify()
    for i,actor,comp,label in updates:
        target = targets[label]
        info = comp.get_editor_property('animation_data')
        actor.modify()
        comp.modify()
        comp.override_animation_data(target,info.get_editor_property('saved_looping'),
            info.get_editor_property('saved_playing'),info.get_editor_property('saved_position'),
            info.get_editor_property('saved_play_rate'))
        parts[i].set_editor_property('loop',target)
    if updates:
        conductor.set_editor_property('cast',parts)
        if not level.save_current_level():
            raise RuntimeError('Could not save the crowd assignments')
    ue.log('Floor dance assignments saved '+str(len(assignments)))


if __name__=='__main__':
    rebuild()
