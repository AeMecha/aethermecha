"""Export the pilot bind mesh and compressed clip samples for verify_control_clearance.py."""
from pathlib import Path
import gzip,json,unreal as u

folder=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))/'OpeningDreamContact'
folder.mkdir(exist_ok=True)
mesh=u.load_asset('/Game/AetherMecha/Characters/TheRuby/AnimeCast/Miners/SK_Ruby_Miner_Tomas')
clip=u.load_asset('/Game/AetherMecha/Environments/RefluxCity/OpeningDream/Performance/A_LanternSeatedControls')
export=u.AssetExportTask()
export.object=mesh;export.filename=str(folder/'Operator.fbx');export.automated=True
export.prompt=False;export.replace_identical=True;export.options=u.FbxExportOption()
export.options.level_of_detail=False;export.options.collision=False
assert u.Exporter.run_asset_export_task(export)
opts=u.AnimPoseEvaluationOptions();opts.optional_skeletal_mesh=mesh
opts.should_retarget=True;opts.evaluation_type=u.AnimDataEvalType.COMPRESSED
P=u.AnimPoseExtensions
space=u.AnimPoseSpaces.WORLD
def values(x):return [*x.translation.to_tuple(),*x.rotation.to_tuple(),*x.scale3d.to_tuple()]
first=P.get_anim_pose_at_time(clip,0.,opts)
bones=list(map(str,P.get_bone_names(first)))
contact_bones=bones  # Shoulder seams can carry spine and clavicle influences.
bind={n:values(P.get_ref_bone_pose(first,n,space)) for n in bones}
poses=[]
for i in range(round(clip.get_play_length()*96)+1):
    p=P.get_anim_pose_at_time(clip,i/96.,opts)
    poses.append([values(P.get_bone_pose(p,n,space)) for n in contact_bones])
with gzip.open(folder/'Hands.json.gz','wt') as stream:
    json.dump(dict(bind=bind,bones=contact_bones,poses=poses),stream,separators=(',',':'))
