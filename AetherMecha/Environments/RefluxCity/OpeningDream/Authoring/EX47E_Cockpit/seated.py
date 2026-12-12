"""Import Jay's unscaled seated take and export his editable source rig."""
import unreal as u
from pathlib import Path
import json,gzip
S=Path(__file__).resolve().parents[2]/'Source/EX47E_Cockpit';F='/Game/AetherMecha/Environments/RefluxCity/OpeningDream/EX47E_Cockpit'
E=u.EditorAssetLibrary;T=u.AssetToolsHelpers.get_asset_tools();E.make_directory(F)
mesh=u.load_asset('/Game/AetherMecha/Characters/Jay/ReferenceEdition/SK_Jay_Reference')
path=F+'/A_Jay_EX47E_Seated'
if E.does_asset_exist(path):clip=u.load_asset(path)
else:
 fac=u.AnimSequenceFactory();fac.target_skeleton=mesh.skeleton;clip=T.create_asset('A_Jay_EX47E_Seated',F,u.AnimSequence,fac)
with gzip.open(S/'Jay_SeatedControls.json.gz','rt') as f:tracks=json.load(f)
c=clip.controller;c.open_bracket('Fit Jay to the raised control station',False)
try:
 c.remove_all_bone_tracks(False);c.set_frame_rate(u.FrameRate(120,1),False);c.set_frame_rate(u.FrameRate(24,1),False);c.set_number_of_frames(u.FrameNumber(336),False)
 for n,data in tracks.items():
  c.add_bone_curve(n,False)
  if all(max(abs(a-b) for a,b in zip(r,data[0]))<1e-7 for r in data):data=data[:1]
  assert c.set_bone_track_keys(n,[u.Vector(*r[:3]) for r in data],[u.Quat(*r[3:7]) for r in data],[u.Vector(*r[7:]) for r in data],False)
finally:c.close_bracket(False)
clip.set_preview_skeletal_mesh(mesh);assert E.save_loaded_asset(clip,False)
t=u.AssetExportTask();t.object=clip;t.filename=str(S/'Pilot/SeatedJay.fbx');t.automated=True;t.prompt=False;t.replace_identical=True
o=u.FbxExportOption();o.bake_material_inputs=u.FbxMaterialBakeMode.DISABLED;o.export_preview_mesh=True;o.collision=False;o.level_of_detail=False;o.export_morph_targets=False;t.options=o
assert u.Exporter.run_asset_export_task(t);print('EX47 SUCCESS')
