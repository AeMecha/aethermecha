"""Sample the existing seated performances and skeletons for the bar insert."""
import sys,json,gzip,unreal as u
from pathlib import Path
here=Path(__file__).resolve().parent;sys.path.insert(0,str(here))
from bar_timing import FIRST,LENGTH
source=here.parent/'Source'
club='/Game/AetherMecha/Cinematics/RefluxCity/SensualPrime'
u.get_editor_subsystem(u.LevelEditorSubsystem).load_level(club+'/L_TheRuby_SensualPrime')
seq=u.load_asset(club+'/Edit/LS_SensualPrime')
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
actors={a.get_actor_label():a for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()}
def unpack(t):return [*t.translation.to_tuple(),*t.rotation.to_tuple(),*t.scale3d.to_tuple()]
for role,name in [('Smoker','Miner 06 - Harlan'),('Beer','Miner 05 - Ivo')]:
    actor=actors[name];sk=actor.skeletal_mesh_component
    binding=next(b for b in seq.get_bindings() if str(b.get_display_name())==name)
    sections=binding.find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack)[0].get_sections()
    pose=u.AnimPoseExtensions;reference=pose.get_reference_pose(sk.skeletal_mesh_asset.skeleton)
    names=[str(n) for n in pose.get_bone_names(reference)];space=u.AnimPoseSpaces.LOCAL
    bones={n:[str(sk.get_parent_bone(n)),unpack(pose.get_bone_pose(reference,n,space)),unpack(pose.get_bone_pose(reference,n,u.AnimPoseSpaces.WORLD))] for n in names}
    tracks={n:[] for n in names}
    for j in range(LENGTH+1):
        frame=FIRST+j
        s=next(s for s in sections if s.get_start_frame()<=frame<s.get_end_frame())
        p=s.params;anim=p.animation
        hz=seq.get_tick_resolution().numerator/seq.get_tick_resolution().denominator
        start=p.start_frame_offset.value/hz;dur=anim.get_play_length()-start-p.end_frame_offset.value/hz
        sec=(((frame-s.get_start_frame())/24+p.first_loop_start_frame_offset.value/hz)%dur)+start
        pos=pose.get_anim_pose_at_time(anim,sec,u.AnimPoseEvaluationOptions())
        for n in names:tracks[n].append(unpack(pose.get_bone_pose(pos,n,space)))
    with gzip.open(source/(role+'_SeatedSource.json.gz'),'wt') as f:
        json.dump(dict(actor=name,transform=unpack(sk.get_world_transform()),bones=bones,tracks=tracks),f,separators=(',',':'))
    print('RAIL SOURCE',role,len(names),tracks['Bip01-Head'][0])
print('EX47 SUCCESS')
